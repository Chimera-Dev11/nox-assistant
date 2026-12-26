// Starts Nox inside Nox.app, so the Mac shows "Nox" and not "Python" in the Dock and when he asks for the microphone.
// Used by install.sh and by the downloaded app. The downloaded one carries its own Python and runs setup.py first.
#include <limits.h>
#include <mach-o/dyld.h>
#include <spawn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

extern char **environ;
int Py_BytesMain(int argc, char **argv);

int main(void) {
    char raw[PATH_MAX], me[PATH_MAX], res[PATH_MAX], python[PATH_MAX], setup[PATH_MAX], venv[PATH_MAX], nox[PATH_MAX], keep[PATH_MAX], path[PATH_MAX * 3];
    uint32_t size = sizeof raw;
    const char *home = getenv("HOME"), *old = getenv("PATH");
    if (!home || _NSGetExecutablePath(raw, &size) || !realpath(raw, me)) return 1;
    *strrchr(me, '/') = 0;                                   // Nox.app/Contents/MacOS
    *strrchr(me, '/') = 0;                                   // Nox.app/Contents
    snprintf(res, sizeof res, "%s/Resources", me);
    snprintf(python, sizeof python, "%s/python/bin/python3.12", res);
    snprintf(setup, sizeof setup, "%s/setup.py", res);
    snprintf(venv, sizeof venv, "%s/Nox/venv/bin/python", home);
    snprintf(nox, sizeof nox, "%s/Nox/nox.py", home);
    if (!access(python, X_OK)) {
        snprintf(path, sizeof path, "%s/bin:%s/ollama:%s", res, res, old ? old : "/usr/bin:/bin:/usr/sbin:/sbin");
        setenv("PATH", path, 1);
        snprintf(keep, sizeof keep, "%s/Nox/venv/cache", home);
        setenv("NUMBA_CACHE_DIR", keep, 1);                  // part of the speech model's code. It would write inside the signed app
        char *args[] = {python, "-I", setup, NULL};
        pid_t child;
        int how;
        if (posix_spawn(&child, python, NULL, NULL, args, environ) || waitpid(child, &how, 0) < 0 || how) return 1;
    }
    char *args[] = {venv, nox, NULL};
    return Py_BytesMain(2, args);
}
