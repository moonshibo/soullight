using System;
using System.Diagnostics;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Windows.Forms;

static class SoulLightLauncher
{
    [STAThread]
    static int Main(string[] args)
    {
        string runtime = Path.Combine(Path.GetTempPath(), "SoulLight-" + Guid.NewGuid().ToString("N"));
        bool smokeTest = args.Length == 1 && args[0] == "--smoke-test";
        try
        {
            using (Stream payload = Assembly.GetExecutingAssembly().GetManifestResourceStream("SoulLightPayload"))
            using (ZipArchive archive = new ZipArchive(payload, ZipArchiveMode.Read))
                archive.ExtractToDirectory(runtime);

            var start = new ProcessStartInfo(Path.Combine(runtime, "pythonw.exe"),
                "source\\main.py" + (smokeTest ? " --smoke-test" : ""));
            start.WorkingDirectory = runtime;
            start.UseShellExecute = false;
            start.CreateNoWindow = true;
            using (Process process = Process.Start(start))
            {
                process.WaitForExit();
                if (process.ExitCode != 0)
                    throw new InvalidOperationException("The game exited with code " + process.ExitCode + ".");
            }
            return 0;
        }
        catch (Exception error)
        {
            if (!smokeTest)
                MessageBox.Show(error.Message, "Soul Light could not start");
            return 1;
        }
        finally
        {
            try { if (Directory.Exists(runtime)) Directory.Delete(runtime, true); }
            catch (IOException) {}
            catch (UnauthorizedAccessException) {}
        }
    }
}
