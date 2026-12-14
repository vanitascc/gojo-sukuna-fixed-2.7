// Minimal selective extractor for ELDEN RING Data*.bhd/bdt archives.
// Usage: ErExtract.exe <gameDir> <keyDir> <outDir> <listFile>
using System;
using System.Collections.Generic;
using System.IO;
using System.Numerics;
using System.Security.Cryptography;
using System.Text;

class ErExtract
{
    class Entry { public ulong Hash; public int Padded, Unpadded; public long Offset, AesOffset; }

    static int DerLen(byte[] d, ref int p)
    {
        int l = d[p++];
        if ((l & 0x80) == 0) return l;
        int n = l & 0x7F; l = 0;
        for (int i = 0; i < n; i++) l = (l << 8) | d[p++];
        return l;
    }

    static BigInteger DerInt(byte[] d, ref int p)
    {
        if (d[p++] != 0x02) throw new Exception("bad DER int");
        int len = DerLen(d, ref p);
        byte[] be = new byte[len]; Array.Copy(d, p, be, 0, len); p += len;
        return FromBE(be);
    }

    static BigInteger FromBE(byte[] be)
    {
        byte[] le = new byte[be.Length + 1];
        for (int i = 0; i < be.Length; i++) le[i] = be[be.Length - 1 - i];
        return new BigInteger(le);
    }

    static byte[] ToBE(BigInteger v, int size)
    {
        byte[] le = v.ToByteArray();
        byte[] be = new byte[size];
        for (int i = 0; i < size && i < le.Length; i++) be[size - 1 - i] = le[i];
        return be;
    }

    static byte[] RsaDecrypt(byte[] data, string pemPath)
    {
        string pem = File.ReadAllText(pemPath);
        var sb = new StringBuilder();
        foreach (var line in pem.Split('\n')) if (!line.StartsWith("-----")) sb.Append(line.Trim());
        byte[] der = Convert.FromBase64String(sb.ToString());
        int p = 0;
        if (der[p++] != 0x30) throw new Exception("bad DER seq");
        DerLen(der, ref p);
        BigInteger n = DerInt(der, ref p), e = DerInt(der, ref p);
        int inSize = (int)Math.Ceiling(BigInteger.Log(n, 2) / 8.0);
        int outSize = inSize - 1;
        var ms = new MemoryStream();
        for (int off = 0; off < data.Length; off += inSize)
        {
            byte[] blk = new byte[inSize]; Array.Copy(data, off, blk, 0, Math.Min(inSize, data.Length - off));
            BigInteger m = BigInteger.ModPow(FromBE(blk), e, n);
            ms.Write(ToBE(m, outSize), 0, outSize);
        }
        return ms.ToArray();
    }

    static ulong Hash(string path)
    {
        ulong h = 0;
        foreach (char c in path.ToLowerInvariant().Replace('\\', '/')) h = h * 0x85 + c;
        return h;
    }

    static void Main(string[] args)
    {
        string gameDir = args[0], keyDir = args[1], outDir = args[2];
        var wanted = new List<string>();
        foreach (var l in File.ReadAllLines(args[3])) if (l.Trim().Length > 0) wanted.Add(l.Trim());
        var remaining = new HashSet<string>(wanted);
        foreach (var arc in new[] { "Data0", "Data1", "Data2", "Data3", "DLC" })
        {
            if (remaining.Count == 0) break;
            byte[] bhd = RsaDecrypt(File.ReadAllBytes(Path.Combine(gameDir, arc + ".bhd")), Path.Combine(keyDir, arc + ".pem"));
            if (Encoding.ASCII.GetString(bhd, 0, 4) != "BHD5") throw new Exception(arc + ": decrypt failed");
            var br = new BinaryReader(new MemoryStream(bhd));
            br.BaseStream.Position = 16;
            int bucketCount = br.ReadInt32(), bucketsOffset = br.ReadInt32();
            var map = new Dictionary<ulong, Entry>();
            for (int b = 0; b < bucketCount; b++)
            {
                br.BaseStream.Position = bucketsOffset + b * 8;
                int cnt = br.ReadInt32(), off = br.ReadInt32();
                br.BaseStream.Position = off;
                for (int i = 0; i < cnt; i++)
                {
                    var en = new Entry();
                    en.Hash = br.ReadUInt64(); en.Padded = br.ReadInt32(); en.Unpadded = br.ReadInt32();
                    en.Offset = br.ReadInt64(); br.ReadInt64(); en.AesOffset = br.ReadInt64();
                    map[en.Hash] = en;
                }
            }
            Console.WriteLine(arc + ": " + map.Count + " entries");
            using (var bdt = File.OpenRead(Path.Combine(gameDir, arc + ".bdt")))
            {
                foreach (var path in new List<string>(remaining))
                {
                    Entry en;
                    if (!map.TryGetValue(Hash(path), out en)) continue;
                    byte[] data = new byte[en.Padded];
                    bdt.Position = en.Offset;
                    int read = 0; while (read < data.Length) { int r = bdt.Read(data, read, data.Length - read); if (r <= 0) break; read += r; }
                    if (en.AesOffset != 0)
                    {
                        br.BaseStream.Position = en.AesOffset;
                        byte[] key = br.ReadBytes(16);
                        int rc = br.ReadInt32();
                        using (var aes = new AesManaged { Mode = CipherMode.ECB, Padding = PaddingMode.None, KeySize = 128, Key = key })
                        using (var dec = aes.CreateDecryptor())
                        {
                            for (int i = 0; i < rc; i++)
                            {
                                long s = br.ReadInt64(), e = br.ReadInt64();
                                if (s == -1 || e == -1 || s == e) continue;
                                dec.TransformBlock(data, (int)s, (int)(e - s), data, (int)s);
                            }
                        }
                    }
                    int size = en.Unpadded > 0 ? en.Unpadded : en.Padded;
                    string outPath = Path.Combine(outDir, path.TrimStart('/').Replace('/', Path.DirectorySeparatorChar));
                    Directory.CreateDirectory(Path.GetDirectoryName(outPath));
                    using (var f = File.Create(outPath)) f.Write(data, 0, size);
                    Console.WriteLine("  extracted " + path + " (" + size + " bytes)");
                    remaining.Remove(path);
                }
            }
        }
        foreach (var r in remaining) Console.WriteLine("NOT FOUND: " + r);
    }
}
