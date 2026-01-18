# Windows Usage Guide

## Cross-Drive Operations (C:, D:, etc.)

**✅ YES, this works between different drives on Windows!**

The system uses `pathlib.Path` and `shutil.copy2`, which handle cross-drive operations correctly on Windows.

### Examples

```cmd
REM Organize from C: drive to D: drive
python main.py --root C:\Users\YourName\Downloads --target D:\OrganizedFiles

REM Organize from D: drive to E: drive
python main.py --root D:\MyFiles --target E:\Organized

REM Dry run first (SAFE)
python main.py --root C:\Downloads --target D:\OrganizedFiles

REM Live mode (moves files)
python main.py --root C:\Downloads --target D:\OrganizedFiles --live
```

## Running from Specific Locations

### Option 1: Change Directory First

```cmd
cd C:\Path\To\FileU
python main.py --root D:\Source --target E:\Target
```

### Option 2: Use Full Path to Script

```cmd
python C:\Path\To\FileU\main.py --root D:\Source --target E:\Target
```

### Option 3: Use Python Module Syntax

```cmd
cd C:\Path\To\FileU
python -m main --root D:\Source --target E:\Target
```

## Windows-Specific Commands

### PowerShell

```powershell
# Dry run
python .\main.py --root C:\Users\$env:USERNAME\Downloads --target D:\OrganizedFiles

# Live mode
python .\main.py --root C:\Users\$env:USERNAME\Downloads --target D:\OrganizedFiles --live
```

### Command Prompt (CMD)

```cmd
REM Dry run
python main.py --root C:\Users\%USERNAME%\Downloads --target D:\OrganizedFiles

REM Live mode
python main.py --root C:\Users\%USERNAME%\Downloads --target D:\OrganizedFiles --live
```

### With Custom Log Directory

```cmd
python main.py --root C:\Source --target D:\Target --log-dir E:\Logs\FileOrganizer
```

## Potential Issues & Solutions

### 1. Path Length Limits ⚠️

**Issue:** Windows has a 260-character path limit by default.

**Solution:**
- Keep target paths short
- Use drive root when possible: `D:\Files` instead of `C:\Users\VeryLongName\Documents\OrganizedFiles`
- Enable Windows long path support (Windows 10+):
  1. Run as Administrator
  2. Edit Group Policy: `gpedit.msc`
  3. Navigate to: `Computer Configuration > Administrative Templates > System > Filesystem`
  4. Enable "Enable Win32 long paths"

**Fixed in code:** System validates path length and warns if exceeded.

### 2. Permission Denied Errors

**Issue:** Accessing system folders or protected files.

**Solutions:**
- Run as Administrator (if needed)
- Avoid organizing system folders (Windows, Program Files, etc.)
- Check file permissions
- Ensure target drive is writable

**Fixed in code:** System skips protected/system folders automatically.

### 3. Cross-Drive Space Checking

**Issue:** Disk space check now verifies both source and target drives.

**Fixed in code:** Updated to check both root and target drive space.

### 4. File Paths with Spaces

**Issue:** Paths with spaces need proper quoting.

**Solution:** Use quotes around paths with spaces:
```cmd
python main.py --root "C:\My Files\Downloads" --target "D:\Organized Files"
```

**Fixed in code:** `argparse` handles quoted paths automatically.

### 5. UNC Paths (Network Drives)

**Issue:** Network paths like `\\server\share\folder` may have issues.

**Status:** Should work, but test with dry-run first. May have slower performance.

### 6. Hidden Files and System Files

**Issue:** Windows creates hidden files (Thumbs.db, desktop.ini, etc.).

**Fixed in code:** System ignores hidden files (starting with `.`) and system file extensions.

### 7. Junction Points and Symbolic Links

**Issue:** Windows uses junction points and symlinks which could cause loops.

**Fixed in code:** `pathlib.resolve()` handles this, but be cautious with system folders.

## Testing Cross-Drive Operations

1. **Test with Dry Run:**
   ```cmd
   python main.py --root C:\TestSource --target D:\TestTarget
   ```

2. **Verify Logs:**
   Check `logs/operations.log` to see all planned operations.

3. **Small Test:**
   ```cmd
   REM Create test folders
   mkdir C:\TestSource
   mkdir D:\TestTarget
   
   REM Copy a few test files to C:\TestSource
   REM Then run:
   python main.py --root C:\TestSource --target D:\TestTarget --live
   ```

4. **Verify Results:**
   Check that files are in `D:\TestTarget\ByType\` correctly.

## Performance Considerations

- **Same Drive:** Move operation (fast)
- **Cross-Drive:** Copy + Verify + Delete (slower, but safer)
- **Network Drives:** May be slow, test first

## Windows-Specific Safety Features

✅ Path length validation (warns before issues)
✅ Both drives' space checked before operations
✅ Cross-drive operations use copy-verify-move (safe)
✅ Handles Windows path separators automatically
✅ Skips Windows system folders
✅ Handles case-insensitive folder matching

## Quick Reference

```cmd
REM Basic usage (dry-run)
python main.py --root <source> --target <destination>

REM Live mode (actual file operations)
python main.py --root <source> --target <destination> --live

REM With custom log location
python main.py --root <source> --target <destination> --log-dir <log_path>
```

## Important Notes

1. **Always dry-run first** - Especially on Windows with cross-drive operations
2. **Check disk space** - System now checks both drives
3. **Path length** - Keep paths short or enable long path support
4. **Permissions** - May need admin rights for some locations
5. **Network drives** - Test thoroughly before live operations
