# Dialog Desktop Monitor

An unofficial desktop widget for checking your MyDialog data allowance and account balance. I started this project to check my balance without opening the portal every time.

![Dashboard showing sample data allowance and balance](docs/dashboard.png)

## Download for Windows

Open [Releases](../../releases) and download `DialogMonitor-windows-x64.zip` from the v2.0.0 release. Extract it to a folder you can write to, such as a folder in Documents, and open `DialogMonitor.exe`.

You need Google Chrome, internet access, and a MyDialog account. The packaged download does not require a separate Python installation.

## Download for Linux

Download `DialogMonitor-linux-x64.tar.gz` from [Releases](../../releases). From the folder containing the download, run:

```sh
mkdir -p ~/DialogMonitor
tar -xzf DialogMonitor-linux-x64.tar.gz -C ~/DialogMonitor
~/DialogMonitor/DialogMonitor
```

The Linux x64 download was tested on Ubuntu 26.04 Desktop with Google Chrome.

## Connect your account

1. Open the app and select **Connect Account**.
2. Sign in to MyDialog in the Chrome window. Complete OTP verification if prompted.
3. Close the login Chrome window after signing in. The app then tries to read your account details.
4. Use the refresh button to check again. The app also refreshes hourly while it is open.

The app saves a separate Chrome profile in a `browser_data` folder next to the executable or source script. Keep that folder private. MyDialog controls when your session expires.

## Troubleshooting

- If **Session Expired** appears, try refreshing after checking your internet connection and whether MyDialog opens in Chrome. Browser or portal errors can also show this screen. Select **Connect Account** to sign in again if needed.
- If Chrome fails to open, check that Chrome is installed and that you can write to the folder where you extracted the app. The first launch may need internet access to download a compatible ChromeDriver.
- If the app displays `0 GB` unexpectedly, verify your allowance in MyDialog. This version also displays `0 GB` when it cannot read the allowance.

## Run from source

Use Python 3.12 with Tk support and Google Chrome. Create and activate a virtual environment, then run:

```sh
python -m pip install -r requirements.txt
python production_app.py
```

## Build a desktop download

Run these commands on the target OS using Python 3.12 with Tk support:

```sh
python -m pip install -r requirements-build.txt
python -m PyInstaller --clean --noconfirm DialogMonitor.spec
```

The executable is written to `dist/`. The manual **Build desktop downloads** workflow packages Windows x64 and Linux x64 separately.

## Contributing

Create a short-lived branch from `main` and open a pull request. Wait for the **Package desktop app** check to pass, then squash-merge. Release builds use version tags and the manual **Build desktop downloads** workflow. Publish an archive after testing that exact build on its target desktop.

## Disclaimer

This is an independent project and is not affiliated with or endorsed by Dialog Axiata PLC. Changes to MyDialog can affect what the widget can read.
