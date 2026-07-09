# AppLister - Update Roadmap (v2.0.0)

This document outlines the features planned for the next major release of AppLister.

## Planned Features: Application Configuration & State Backup

The next release will introduce a **state-preservation backup** module targeting configuration directories and registry keys of installed applications. This allows migrating configurations, extensions, and sessions to other systems without re-login or reconfiguration.

### Target Applications & Paths
1. **VS Code**:
   - Files: `%APPDATA%\Code`, `%USERPROFILE%\.vscode`
   - Registry: `HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\VSCode`
2. **Brave Browser**:
   - Files: `%LOCALAPPDATA%\BraveSoftware\Brave-Browser\User Data`
   - Registry: `HKCU\Software\BraveSoftware`
3. **Google Chrome**:
   - Files: `%LOCALAPPDATA%\Google\Chrome\User Data`
   - Registry: `HKCU\Software\Google\Chrome`
4. **Obsidian**:
   - Files: `%APPDATA%\obsidian`
   - Registry: `HKCU\Software\Obsidian`
5. **Git Configuration**:
   - Files: `%USERPROFILE%\.gitconfig`
6. **Telegram Desktop**:
   - Files: `%APPDATA%\Telegram Desktop`
7. **Discord**:
   - Files: `%APPDATA%\discord`

### Mechanics
- **Registry Export**: Runs `reg export` to save configuration registries to `.reg` files.
- **Zip Compression**: Packs selected application data directories and exported `.reg` files into a unified backup archive (`.zip`).
- **Restoration**: Copies folders back to their original AppData locations and runs `reg import` to write keys back into the Windows Registry.
