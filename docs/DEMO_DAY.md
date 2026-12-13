# Demo Day Setup (running on the professor's computer)

The demo runs live on the professor's computer, so we can't assume anything is installed. **Do this a day early if you can**, or at least 10 minutes before class. Email the professor ahead of time and ask: is Python installed, and can we install packages?

## Steps (Windows)

1. **Check Python.** Open Command Prompt and type `py --version`. You need 3.10 or newer. On a Mac, use `python3 --version`.
   - Nothing happens or "not recognized": Python isn't installed. Go to the backup plan below.
2. **Download the app.** Go to https://github.com/LayneHall/CyberShield, click the green **Code** button, then **Download ZIP**.
3. **Extract the zip first.** Right-click the zip in Downloads and pick **Extract All**. Don't run it from inside the zip, because Windows only shows you a preview and the app can't find its files or save anything there.
4. **Open a terminal in the extracted folder.** Open the folder (the one with `app.py` in it), click the address bar, type `cmd` and press Enter.
5. **Install the two packages:** `py -m pip install -r requirements.txt`
   - "Access denied" or no admin rights: use `py -m pip install --user -r requirements.txt`
6. **Start the app:** `py app.py`
7. **Quick check:** import `sample_data/vulnerable_org_v1.csv`. You should see 55/100, High.

The app saves its database (`cybershield.db`) and reports into its own folder, wherever you extracted it, so Downloads or the Desktop work fine. We tested launching it from a different folder and it still saved in the right place. Avoid folders the computer locks down, like Program Files or a read-only network drive.

## The slides

The slides are in the repo, so they come with the ZIP. They're also downloadable on their own from GitHub:
- `docs/presentation/CyberShield_slides.pptx`: opens in PowerPoint, with the speaker notes for each slide
- `docs/presentation/CyberShield_slides.pdf`: the same 4 slides as a PDF, if PowerPoint isn't installed

Put a copy on a USB stick too, just in case.

## If something goes wrong

| Problem | Fix |
|---|---|
| No Python | Use the backup laptop |
| No internet, so pip can't download | Use the backup laptop. The app itself never needs internet, only the one-time install does |
| pip says no permission | Add `--user` (step 5) |
| `ModuleNotFoundError: pandas` or `seaborn` | Step 5 didn't finish. Run it again and read the last line |
| `No module named tkinter` | Python was installed without Tkinter. Use the backup laptop |
| Window opens but looks squished | It's fine. Maximize the window |

## Backup plan (have both ready)

1. **A laptop that already runs the app.** Install everything and run through the demo on it the night before. Bring the charger and a laptop-to-projector adapter (HDMI or USB-C).
2. **A 2-minute screen recording of the demo**, saved on that laptop and on a USB stick. On Windows, Win+Alt+R records the window (Xbox Game Bar). On a Mac, use Cmd+Shift+5. Follow the same steps as slide 3.

If the live setup fails, don't troubleshoot in front of the class. Say "we'll switch to our backup" and move on.
