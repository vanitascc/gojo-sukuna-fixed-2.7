// ELDEN RING regulation.bin helper.
//   RegTool.exe dump  <regulation.bin> <out.bnd>            decrypt + decompress
//   RegTool.exe fixver <in.bin> <out.bin> <oldVer> <newVer> swap version string (same length)
using System;
using System.IO;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;

class RegTool
{
    [DllImport("libzstd.dll", CallingConvention = CallingConvention.Cdecl)]
    static extern UIntPtr ZSTD_decompress(byte[] dst, UIntPtr dstCap, byte[] src, UIntPtr srcSize);
    [DllImport("libzstd.dll", CallingConvention = CallingConvention.Cdecl)]
    static extern UIntPtr ZSTD_compress(byte[] dst, UIntPtr dstCap, byte[] src, UIntPtr srcSize, int level);
    [DllImport("libzstd.dll", CallingConvention = CallingConvention.Cdecl)]
    static extern UIntPtr ZSTD_compressBound(UIntPtr srcSize);
    [DllImport("libzstd.dll", CallingConvention = CallingConvention.Cdecl)]
    static extern uint ZSTD_isError(UIntPtr code);
    [DllImport("libzstd.dll", CallingConvention = CallingConvention.Cdecl)]
    static extern IntPtr ZSTD_createCCtx();
    [DllImport("libzstd.dll", CallingConvention = CallingConvention.Cdecl)]
    static extern UIntPtr ZSTD_freeCCtx(IntPtr cctx);
    [DllImport("libzstd.dll", CallingConvention = CallingConvention.Cdecl)]
    static extern UIntPtr ZSTD_CCtx_setParameter(IntPtr cctx, int param, int value);
    [DllImport("libzstd.dll", CallingConvention = CallingConvention.Cdecl)]
    static extern UIntPtr ZSTD_compress2(IntPtr cctx, byte[] dst, UIntPtr dstCap, byte[] src, UIntPtr srcSize);
    const int ZSTD_c_compressionLevel = 100, ZSTD_c_contentSizeFlag = 200, ZSTD_c_checksumFlag = 201;

    static readonly byte[] Key = {
        0x99, 0xBF, 0xFC, 0x36, 0x6A, 0x6B, 0xC8, 0xC6, 0xF5, 0x82, 0x7D, 0x09, 0x36, 0x02, 0xD6, 0x76,
        0xC4, 0x28, 0x92, 0xA0, 0x1C, 0x20, 0x7F, 0xB0, 0x24, 0xD3, 0xAF, 0x4E, 0x49, 0x3F, 0xEF, 0x99 };

    static Aes MakeAes(byte[] iv)
    {
        var a = Aes.Create(); a.Mode = CipherMode.CBC; a.Padding = PaddingMode.None; a.KeySize = 256; a.Key = Key; a.IV = iv; return a;
    }

    static byte[] Decrypt(byte[] file)
    {
        byte[] iv = new byte[16]; Array.Copy(file, iv, 16);
        using (var a = MakeAes(iv)) using (var d = a.CreateDecryptor())
            return d.TransformFinalBlock(file, 16, file.Length - 16);
    }

    static byte[] Encrypt(byte[] plain)
    {
        int padded = (plain.Length + 15) / 16 * 16;
        byte[] buf = new byte[padded]; Array.Copy(plain, buf, plain.Length);
        byte[] iv = new byte[16]; using (var rng = RandomNumberGenerator.Create()) rng.GetBytes(iv);
        using (var a = MakeAes(iv)) using (var e = a.CreateEncryptor())
        {
            byte[] enc = e.TransformFinalBlock(buf, 0, buf.Length);
            byte[] outb = new byte[16 + enc.Length]; Array.Copy(iv, outb, 16); Array.Copy(enc, 0, outb, 16, enc.Length); return outb;
        }
    }

    static int BE(byte[] b, int o) { return (b[o] << 24) | (b[o + 1] << 16) | (b[o + 2] << 8) | b[o + 3]; }
    static void SetBE(byte[] b, int o, int v) { b[o] = (byte)(v >> 24); b[o + 1] = (byte)(v >> 16); b[o + 2] = (byte)(v >> 8); b[o + 3] = (byte)v; }
    static int Find(byte[] b, string s, int start) { var p = Encoding.ASCII.GetBytes(s); for (int i = start; i <= b.Length - p.Length; i++) { int j = 0; while (j < p.Length && b[i + j] == p[j]) j++; if (j == p.Length) return i; } return -1; }

    static void Main(string[] args)
    {
        byte[] dcx = Decrypt(File.ReadAllBytes(args[1]));
        if (Encoding.ASCII.GetString(dcx, 0, 4) != "DCX\0") throw new Exception("not DCX after decrypt - wrong key?");
        if (args[0] == "reenc") { File.WriteAllBytes(args[2], Encrypt(dcx)); Console.WriteLine("re-encrypted unchanged"); return; }
        if (args[0] == "hdr")
        {
            Console.WriteLine(BitConverter.ToString(dcx, 0, 96).Replace("-", " "));
            Console.WriteLine("decrypted length " + dcx.Length + ", last 32: " + BitConverter.ToString(dcx, dcx.Length - 32, 32).Replace("-", " "));
            return;
        }
        int dcs = Find(dcx, "DCS\0", 0), dcp = Find(dcx, "DCP\0", 0), dca = Find(dcx, "DCA\0", 0);
        string algo = Encoding.ASCII.GetString(dcx, dcp + 4, 4);
        int usize = BE(dcx, dcs + 4), csize = BE(dcx, dcs + 8), dataOff = dca + BE(dcx, dca + 4);
        Console.WriteLine("DCX " + algo + " uncompressed=" + usize + " compressed=" + csize + " dataOff=" + dataOff + " trailing=" + (dcx.Length - dataOff - csize));
        if (algo != "ZSTD") throw new Exception("only ZSTD supported");
        byte[] comp = new byte[csize]; Array.Copy(dcx, dataOff, comp, 0, csize);
        byte[] raw = new byte[usize];
        var r = ZSTD_decompress(raw, (UIntPtr)usize, comp, (UIntPtr)csize);
        if (ZSTD_isError(r) != 0 || (int)r != usize) throw new Exception("zstd decompress failed");
        Console.WriteLine("inner magic " + Encoding.ASCII.GetString(raw, 0, 4) + " version " + Encoding.ASCII.GetString(raw, 0x18, 8));
        if (args[0] == "dump") { File.WriteAllBytes(args[2], raw); return; }

        string oldV = args[3], newV = args[4];
        if (oldV.Length != newV.Length) throw new Exception("version lengths differ");
        if (Encoding.ASCII.GetString(raw, 0x18, oldV.Length) != oldV) throw new Exception("old version not at 0x18");
        Encoding.ASCII.GetBytes(newV).CopyTo(raw, 0x18);
        int bound = (int)ZSTD_compressBound((UIntPtr)raw.Length);
        byte[] nc = new byte[bound];
        // Match vanilla's frame style: no content-size field, no checksum.
        IntPtr cctx = ZSTD_createCCtx();
        ZSTD_CCtx_setParameter(cctx, ZSTD_c_compressionLevel, 21);
        ZSTD_CCtx_setParameter(cctx, ZSTD_c_contentSizeFlag, 0);
        ZSTD_CCtx_setParameter(cctx, ZSTD_c_checksumFlag, 0);
        // Small window like WitchyBND's output: the game's decoder crashes on long-range matches.
        ZSTD_CCtx_setParameter(cctx, 101 /* ZSTD_c_windowLog */, 16);
        var n = ZSTD_compress2(cctx, nc, (UIntPtr)bound, raw, (UIntPtr)raw.Length);
        ZSTD_freeCCtx(cctx);
        if (ZSTD_isError(n) != 0) throw new Exception("zstd compress failed");
        int ncs = (int)n;
        // Pad with a zstd skippable frame so the data ends exactly on a 16-byte
        // AES block boundary, like vanilla (no stray bytes after the frame).
        int pad = (16 - (dataOff + ncs) % 16) % 16;
        if (pad > 0 && pad < 8) pad += 16;
        int total = ncs + pad;
        byte[] outDcx = new byte[dataOff + total];
        Array.Copy(dcx, outDcx, dataOff);
        Array.Copy(nc, 0, outDcx, dataOff, ncs);
        if (pad > 0)
        {
            int p = dataOff + ncs;
            BitConverter.GetBytes(0x184D2A50u).CopyTo(outDcx, p);      // skippable frame magic (LE)
            BitConverter.GetBytes((uint)(pad - 8)).CopyTo(outDcx, p + 4); // frame payload size (LE)
        }
        SetBE(outDcx, dcs + 8, total);
        if (outDcx.Length % 16 != 0) throw new Exception("alignment bug");
        File.WriteAllBytes(args[2], Encrypt(outDcx));
        Console.WriteLine("wrote " + args[2] + " compressed=" + ncs);
    }
}
