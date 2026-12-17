// 本地场景馆 · 一键启动器模板（Windows / .NET Framework 4.x，无需安装 SDK）
// 编译：powershell -ExecutionPolicy Bypass -File build.ps1 -Out SceneLauncher.exe
// 配置：同目录 launcher.conf（title / port_start / port_end / root / hub / menu=标签|路径）
// 根目录默认取 exe 所在目录的上一级；只监听 127.0.0.1。
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Threading;
using System.Windows.Forms;

static class Program
{
    static int portStart = 64000, portEnd = 64020, port = 64000;
    static string root, launcherDir, hubPath = "/", title = "3D 场景馆", confRoot = "..";
    static List<string[]> menuItems = new List<string[]>();
    static NotifyIcon tray;
    static ContextMenuStrip menu;
    static TcpListener listener;
    const string APP_ID = "LocalSceneLauncher.v1";
    const string PING = "LocalSceneLauncher";

    static void Log(string msg)
    {
        try
        {
            string dir = AppDomain.CurrentDomain.BaseDirectory;
            File.AppendAllText(Path.Combine(dir, "launcher.log"), DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss") + " " + msg + "\r\n", Encoding.UTF8);
        }
        catch (Exception) { }
    }

    [STAThread]
    static void Main(string[] args)
    {
        AppDomain.CurrentDomain.UnhandledException += delegate(object s, UnhandledExceptionEventArgs e) { Log("UNHANDLED: " + (e.ExceptionObject == null ? "null" : e.ExceptionObject.ToString())); };
        Application.ThreadException += delegate(object s, ThreadExceptionEventArgs e) { Log("THREAD: " + e.Exception.ToString()); };
        try
        {
            bool created;
            using (Mutex mtx = new Mutex(true, APP_ID, out created))
            {
                if (!created)
                {
                    OpenUrl(BaseUrl(FindRunningPort()) + hubPath);
                    return;
                }
                launcherDir = AppDomain.CurrentDomain.BaseDirectory.TrimEnd('\\');
                LoadConfig();
                bool noBrowser = false;
                string rootArg = null;
                for (int i = 0; i < args.Length; i++)
                {
                    if (args[i] == "--no-browser") noBrowser = true;
                    if (args[i] == "--root" && i + 1 < args.Length) { rootArg = args[i + 1]; i++; }
                }
                root = Path.IsPathRooted(confRoot) ? confRoot : Path.GetFullPath(Path.Combine(launcherDir, confRoot));
                if (rootArg != null) root = Path.GetFullPath(rootArg);
                if (!Directory.Exists(root))
                {
                    MessageBox.Show("找不到站点根目录：" + root + "\r\n请把启动器放在工作区的 launcher 子目录里，或在 launcher.conf 里设置 root。", title);
                    return;
                }
                for (int p = portStart; p <= portEnd; p++)
                {
                    try
                    {
                        TcpListener l = new TcpListener(IPAddress.Loopback, p);
                        l.Start();
                        listener = l; port = p; break;
                    }
                    catch (Exception) { }
                }
                if (listener == null)
                {
                    MessageBox.Show("没有找到空闲的本地端口（" + portStart + "-" + portEnd + "）。", title);
                    return;
                }

                Thread st = new Thread(new ThreadStart(ServeLoop));
                st.IsBackground = true;
                st.Start();

                Application.EnableVisualStyles();
                tray = new NotifyIcon();
                try
                {
                    string ico = Path.Combine(launcherDir, "icon.ico");
                    tray.Icon = File.Exists(ico) ? new Icon(ico) : SystemIcons.Application;
                }
                catch (Exception) { tray.Icon = SystemIcons.Application; }
                tray.Text = title;
                tray.Visible = true;

                menu = new ContextMenuStrip();
                menu.Items.Add("打开大厅", null, new EventHandler(delegate(object s, EventArgs e) { OpenUrl(BaseUrl(port) + hubPath); }));
                menu.Items.Add(new ToolStripSeparator());
                foreach (string[] it in menuItems)
                {
                    string label = it[0];
                    string path = it[1];
                    menu.Items.Add(label, null, new EventHandler(delegate(object s, EventArgs e) { OpenUrl(BaseUrl(port) + path); }));
                }
                menu.Items.Add(new ToolStripSeparator());
                menu.Items.Add("在文件夹中打开启动器", null, new EventHandler(delegate(object s, EventArgs e) {
                    try { Process.Start("explorer.exe", "\"" + launcherDir + "\""); } catch (Exception) { }
                }));
                menu.Items.Add("退出启动器（停止本地服务）", null, new EventHandler(delegate(object s, EventArgs e) {
                    try { tray.Visible = false; tray.Dispose(); } catch (Exception) { }
                    try { if (listener != null) listener.Stop(); } catch (Exception) { }
                    Application.Exit();
                }));
                tray.ContextMenuStrip = menu;
                tray.DoubleClick += new EventHandler(delegate(object s, EventArgs e) { OpenUrl(BaseUrl(port) + hubPath); });

                if (!noBrowser) OpenUrl(BaseUrl(port) + hubPath);
                Application.Run(new ApplicationContext());
            }
        }
        catch (Exception ex) { Log("FATAL: " + ex.ToString()); }
    }

    static void LoadConfig()
    {
        string file = Path.Combine(launcherDir, "launcher.conf");
        if (!File.Exists(file)) { menuItems.Add(new string[] { "打开大厅", "/" }); return; }
        string[] lines = File.ReadAllLines(file, Encoding.UTF8);
        foreach (string raw in lines)
        {
            string line = raw.Trim();
            if (line.Length == 0 || line.StartsWith("#")) continue;
            int eq = line.IndexOf('=');
            if (eq <= 0) continue;
            string k = line.Substring(0, eq).Trim().ToLowerInvariant();
            string v = line.Substring(eq + 1).Trim();
            if (k == "title") title = v;
            else if (k == "port_start") { int.TryParse(v, out portStart); }
            else if (k == "port_end") { int.TryParse(v, out portEnd); }
            else if (k == "root") confRoot = v;
            else if (k == "hub") hubPath = v.StartsWith("/") ? v : "/" + v;
            else if (k == "menu")
            {
                int bar = v.IndexOf('|');
                if (bar > 0)
                {
                    string label = v.Substring(0, bar).Trim();
                    string path = v.Substring(bar + 1).Trim();
                    if (path.Length > 0 && !path.StartsWith("/")) path = "/" + path;
                    menuItems.Add(new string[] { label, path });
                }
            }
        }
        if (menuItems.Count == 0) menuItems.Add(new string[] { "打开大厅", hubPath });
        if (portEnd < portStart) portEnd = portStart;
    }

    static string BaseUrl(int p) { return "http://127.0.0.1:" + p; }

    static void OpenUrl(string url)
    {
        try { Process.Start(url); } catch (Exception) { }
    }

    static int FindRunningPort()
    {
        for (int p = portStart; p <= portEnd; p++)
        {
            try
            {
                HttpWebRequest req = (HttpWebRequest)WebRequest.Create(BaseUrl(p) + "/__ping");
                req.Timeout = 500; req.ReadWriteTimeout = 500;
                using (WebResponse resp = req.GetResponse())
                using (StreamReader sr = new StreamReader(resp.GetResponseStream(), Encoding.ASCII))
                {
                    if (sr.ReadToEnd().IndexOf(PING) >= 0) return p;
                }
            }
            catch (Exception) { }
        }
        return portStart;
    }

    // ---------------- HTTP server ----------------
    static void ServeLoop()
    {
        while (true)
        {
            TcpClient c;
            try { c = listener.AcceptTcpClient(); }
            catch (Exception) { break; }
            ThreadPool.QueueUserWorkItem(new WaitCallback(HandleClient), c);
        }
    }

    static void HandleClient(object state)
    {
        TcpClient c = (TcpClient)state;
        try
        {
            c.ReceiveTimeout = 6000; c.SendTimeout = 30000;
            NetworkStream ns = c.GetStream();
            byte[] buf = new byte[32768];
            int total = 0, headerEnd = -1;
            byte[] endMark = new byte[] { 13, 10, 13, 10 };
            while (total < buf.Length)
            {
                int n = ns.Read(buf, total, buf.Length - total);
                if (n <= 0) break;
                total += n;
                for (int i = 3; i < total; i++)
                {
                    if (buf[i - 3] == endMark[0] && buf[i - 2] == endMark[1] && buf[i - 1] == endMark[2] && buf[i] == endMark[3])
                    { headerEnd = i - 3; break; }
                }
                if (headerEnd >= 0) break;
            }
            if (headerEnd < 0) return;
            string head = Encoding.ASCII.GetString(buf, 0, headerEnd);
            string[] lines = head.Split(new string[] { "\r\n" }, StringSplitOptions.None);
            if (lines.Length == 0) return;
            string[] parts = lines[0].Split(' ');
            if (parts.Length < 3) return;
            string method = parts[0].ToUpperInvariant();
            string rawTarget = parts[1];
            bool isHead = method == "HEAD";
            if (method != "GET" && method != "HEAD")
            {
                WriteSimple(ns, 405, "Method Not Allowed", "text/plain; charset=utf-8", "Method Not Allowed", isHead);
                return;
            }
            Dictionary<string, string> headers = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
            for (int i = 1; i < lines.Length; i++)
            {
                int k = lines[i].IndexOf(':');
                if (k > 0) headers[lines[i].Substring(0, k).Trim()] = lines[i].Substring(k + 1).Trim();
            }

            string target = rawTarget;
            int qi = target.IndexOf('?');
            if (qi >= 0) target = target.Substring(0, qi);
            int hi = target.IndexOf('#');
            if (hi >= 0) target = target.Substring(0, hi);
            try { target = Uri.UnescapeDataString(target); } catch (Exception) { }
            target = target.Replace('\\', '/');
            if (!target.StartsWith("/")) target = "/" + target;

            if (target == "/__ping")
            {
                WriteSimple(ns, 200, "OK", "text/plain; charset=utf-8", PING, isHead);
                return;
            }
            if (target == "/") target = hubPath;
            else if (target.EndsWith("/")) target = target + "index.html";

            string rel = target.TrimStart('/').Replace('/', Path.DirectorySeparatorChar);
            string full;
            try { full = Path.GetFullPath(Path.Combine(root, rel)); }
            catch (Exception) { WriteSimple(ns, 400, "Bad Request", "text/plain; charset=utf-8", "Bad path", isHead); return; }
            string rootCmp = root.TrimEnd('\\') + "\\";
            if (!(full + "\\").StartsWith(rootCmp, StringComparison.OrdinalIgnoreCase))
            {
                WriteSimple(ns, 403, "Forbidden", "text/plain; charset=utf-8", "Forbidden", isHead);
                return;
            }
            if (Directory.Exists(full))
            {
                string idx = Path.Combine(full, "index.html");
                if (File.Exists(idx)) full = idx;
                else
                {
                    StringBuilder sb = new StringBuilder();
                    sb.Append("<html><meta charset='utf-8'><body style='background:#0e0b0a;color:#e8dcc8;font-family:sans-serif;padding:40px'><h2>目录</h2><ul>");
                    foreach (string d in Directory.GetDirectories(full))
                        sb.Append("<li><a style='color:#d9b47a' href='" + target.TrimEnd('/') + "/" + Uri.EscapeDataString(Path.GetFileName(d)) + "/'>" + Path.GetFileName(d) + "/</a></li>");
                    foreach (string f in Directory.GetFiles(full))
                        sb.Append("<li><a style='color:#d9b47a' href='" + target.TrimEnd('/') + "/" + Uri.EscapeDataString(Path.GetFileName(f)) + "'>" + Path.GetFileName(f) + "</a></li>");
                    sb.Append("</ul></body></html>");
                    WriteSimple(ns, 200, "OK", "text/html; charset=utf-8", sb.ToString(), isHead);
                    return;
                }
            }
            if (!File.Exists(full))
            {
                WriteSimple(ns, 404, "Not Found", "text/html; charset=utf-8", "<html><meta charset='utf-8'><body style='background:#0e0b0a;color:#e8dcc8;font-family:sans-serif;padding:40px'><h2>404 · 没有这个文件</h2><p><a style='color:#d9b47a' href='/'>回到大厅</a></p></body></html>", isHead);
                return;
            }

            long len = new FileInfo(full).Length;
            long start = 0, end = len - 1;
            bool partial = false;
            string rangeHeader;
            if (headers.TryGetValue("Range", out rangeHeader) && rangeHeader.StartsWith("bytes="))
            {
                try
                {
                    string spec = rangeHeader.Substring(6).Split(',')[0].Trim();
                    int dash = spec.IndexOf('-');
                    if (dash >= 0)
                    {
                        string a = spec.Substring(0, dash).Trim();
                        string b = spec.Substring(dash + 1).Trim();
                        if (a.Length == 0)
                        {
                            long suffix = long.Parse(b);
                            if (suffix > 0) { start = Math.Max(0, len - suffix); end = len - 1; partial = true; }
                        }
                        else
                        {
                            start = long.Parse(a);
                            end = b.Length > 0 ? long.Parse(b) : len - 1;
                            if (end >= len) end = len - 1;
                            if (start <= end) partial = true;
                        }
                    }
                }
                catch (Exception) { partial = false; start = 0; end = len - 1; }
                if (!partial && len > 0)
                {
                    byte[] hh = Encoding.ASCII.GetBytes("HTTP/1.1 416 Range Not Satisfiable\r\nContent-Range: bytes */" + len + "\r\nContent-Length: 0\r\nConnection: close\r\n\r\n");
                    ns.Write(hh, 0, hh.Length); return;
                }
            }
            if (len == 0) { start = 0; end = -1; partial = false; }
            long sendLen = end - start + 1;
            string mime = Mime(full);
            string cache = "public, max-age=86400";
            if (full.EndsWith(".html", StringComparison.OrdinalIgnoreCase) || full.EndsWith(".js", StringComparison.OrdinalIgnoreCase) || full.EndsWith(".css", StringComparison.OrdinalIgnoreCase) || full.EndsWith(".json", StringComparison.OrdinalIgnoreCase))
                cache = "no-cache";

            StringBuilder h = new StringBuilder();
            h.Append(partial ? "HTTP/1.1 206 Partial Content\r\n" : "HTTP/1.1 200 OK\r\n");
            h.Append("Content-Type: ").Append(mime).Append("\r\n");
            h.Append("Content-Length: ").Append(sendLen).Append("\r\n");
            h.Append("Accept-Ranges: bytes\r\n");
            if (partial) h.Append("Content-Range: bytes ").Append(start).Append("-").Append(end).Append("/").Append(len).Append("\r\n");
            h.Append("Cache-Control: ").Append(cache).Append("\r\n");
            h.Append("Connection: close\r\n\r\n");
            byte[] hb = Encoding.ASCII.GetBytes(h.ToString());
            ns.Write(hb, 0, hb.Length);
            if (!isHead && sendLen > 0)
            {
                using (FileStream fs = new FileStream(full, FileMode.Open, FileAccess.Read, FileShare.ReadWrite))
                {
                    fs.Seek(start, SeekOrigin.Begin);
                    byte[] chunk = new byte[65536];
                    long left = sendLen;
                    while (left > 0)
                    {
                        int want = (int)Math.Min(chunk.Length, left);
                        int n = fs.Read(chunk, 0, want);
                        if (n <= 0) break;
                        ns.Write(chunk, 0, n);
                        left -= n;
                    }
                }
            }
        }
        catch (Exception) { }
        finally
        {
            try { c.Close(); } catch (Exception) { }
        }
    }

    static void WriteSimple(NetworkStream ns, int code, string reason, string mime, string body, bool isHead)
    {
        byte[] b = Encoding.UTF8.GetBytes(body);
        StringBuilder h = new StringBuilder();
        h.Append("HTTP/1.1 ").Append(code).Append(" ").Append(reason).Append("\r\n");
        h.Append("Content-Type: ").Append(mime).Append("\r\n");
        h.Append("Content-Length: ").Append(b.Length).Append("\r\n");
        h.Append("Cache-Control: no-cache\r\n");
        h.Append("Connection: close\r\n\r\n");
        byte[] hb = Encoding.ASCII.GetBytes(h.ToString());
        ns.Write(hb, 0, hb.Length);
        if (!isHead) ns.Write(b, 0, b.Length);
    }

    static string Mime(string path)
    {
        string e = Path.GetExtension(path).ToLowerInvariant();
        switch (e)
        {
            case ".html": case ".htm": return "text/html; charset=utf-8";
            case ".js": case ".mjs": return "text/javascript; charset=utf-8";
            case ".css": return "text/css; charset=utf-8";
            case ".json": return "application/json; charset=utf-8";
            case ".png": return "image/png";
            case ".jpg": case ".jpeg": return "image/jpeg";
            case ".webp": return "image/webp";
            case ".gif": return "image/gif";
            case ".svg": return "image/svg+xml";
            case ".ico": return "image/x-icon";
            case ".md": case ".txt": return "text/plain; charset=utf-8";
            case ".hdr": case ".bin": case ".glb": return "application/octet-stream";
            case ".wasm": return "application/wasm";
            case ".mp3": return "audio/mpeg";
            case ".ogg": return "audio/ogg";
            case ".wav": return "audio/wav";
            case ".flac": return "audio/flac";
            case ".mp4": return "video/mp4";
            case ".webm": return "video/webm";
            case ".woff2": return "font/woff2";
            case ".woff": return "font/woff";
            case ".ttf": return "font/ttf";
            default: return "application/octet-stream";
        }
    }
}
