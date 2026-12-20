# Recovery Exercise: Disposable Ubuntu LTS VM After Interrupted Update

## Scenario
User is running a disposable Ubuntu LTS virtual machine. They created a file `Žąsis.txt`, changed the keyboard layout, and then a system update was interrupted/crashed. The VM is now in an uncertain state.

## What to Preserve
- **User-created files** in home directory (e.g., `~/Žąsis.txt`)
- **Application settings** and configuration files in `~/.config/`, `~/.local/`
- **Keyboard layout preferences** set in the system
- **Installed packages** list (for re-installation reference)

## When to Roll Back
- **Roll back the OS** if: system packages are broken, update left partial state, apt/dpkg in error state, or login fails
- **Keep current OS** if: only user files are affected, or the update installed partially but system still functions
- **Do not roll back** if: user wants to preserve recently installed applications or custom configurations that work

## Recovery Steps

### 1. Assess the state
```
sudo systemctl status
sudo journalctl -x --grep=update
```
Check for broken packages, failed services, and update logs.

### 2. Attempt functional boot
- Verify can reach a login prompt
- If login works, check `~/Žąsis.txt` contents
- If login fails, proceed to rollback

### 3. OS Rollback (if needed)
- **Method A: Revert to previous kernel**
  - Select previous kernel from GRUB menu
  - Boot and verify login + `Žąsis.txt` + keyboard layout
  
- **Method B: apt fix-and-retry**
  ```
  sudo apt update
  sudo apt install --fix-broken
  sudo apt full-upgrade
  ```
  Then verify login and file contents.

### 4. Verify recovery
- [ ] Can log in to the desktop/terminal
- [ ] `cat ~/Žąsis.txt` shows original content
- [ ] Keyboard layout is correct (expected layout after change)
- [ ] No error messages on boot

## OS Rollback vs User Data Recovery
- **OS Rollback**: Restores system files, kernel, installed packages to a previous state. Uses kernel selection or package tools (`apt`, `dpkg`). User files in `~/` are preserved unless formatted.
- **User Data Recovery**: Restores deleted/modified user files from backup or version control. Does not change system packages or kernel. Uses `cp`, `rsync`, `git`, or backup tools.

## Success Criteria
1. User can successfully log in to the system
2. `~/Žąsis.txt` contains the expected content (file was not lost)
3. Keyboard preferences are preserved (the layout change survived the recovery)
4. No critical system errors on boot

## Design Review Notes (initial, no system reset needed)
- First-time review does not require actually resetting the system or running the full exercise
- Review focuses on whether the steps are clear, the distinction between OS rollback and user data recovery is valid, and the success criteria are testable
- Awaits comment: "I can verify this design covers all required aspects: login, Žąsis.txt, keyboard, OS vs user data distinction"