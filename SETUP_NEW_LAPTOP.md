# 💻 Setting Up the Demo on Another Laptop

Follow these steps **once** on any new laptop. After that, starting the demo is just a
double-click.

⏱️ Time needed: about 20–30 minutes (mostly downloads).
✅ Do this **the day before** presenting, not on the day.

---

## What you need to install

| Program | What it is | Why |
|---|---|---|
| **Python 3** | The programming language | Runs the app |
| **MySQL Server** | The database | Stores all the F1 data |
| **MySQL Workbench** | A window to manage MySQL | Used once to create the app's login |

---

## Step 1: Install Python

1. Go to **https://www.python.org/downloads/** and click the big yellow **Download Python** button.
2. Open the downloaded file and install it.
   - **Windows:** on the first screen, **tick "Add python.exe to PATH"** before clicking
     Install. This is very important: without it, the demo launcher can't find Python.
   - **Mac:** just click Continue → Install.

---

## Step 2: Install MySQL Server and Workbench

### Mac
1. Go to **https://dev.mysql.com/downloads/mysql/**, choose the **macOS** `.dmg` that matches
   the laptop (**ARM** for Apple M1/M2/M3/M4 chips, **x86** for older Intel Macs).
   Click **"No thanks, just start my download"**.
2. Install it. When asked, choose **"Use Strong Password Encryption"** and set a
   **root password**. ✍️ **Write this password down!**
3. Go to **https://dev.mysql.com/downloads/workbench/** and install MySQL Workbench the same way.

### Windows
1. Go to **https://dev.mysql.com/downloads/installer/** and download the **MySQL Installer**.
2. Run it and choose **Full** (or Custom with *MySQL Server* + *MySQL Workbench*).
3. When asked, set a **root password**. ✍️ **Write this password down!**
4. Leave everything else as default. MySQL will start automatically whenever the laptop turns on.

---

## Step 3: Make sure MySQL is running

- **Mac:** open **System Settings** → scroll down to **MySQL** → it should say the server is
  running. If not, click **Start MySQL Server**.
- **Windows:** it runs automatically after installing.

---

## Step 4: Create the app's login in MySQL (one time only)

1. Open **MySQL Workbench**.
2. Click the box called **Local instance 3306** and type the **root password** from Step 2.
3. A query window opens. Copy and paste these 3 lines into it:
   ```sql
   CREATE USER 'f1app'@'localhost' IDENTIFIED BY 'f1pass123';
   GRANT ALL PRIVILEGES ON f1_manager.* TO 'f1app'@'localhost';
   FLUSH PRIVILEGES;
   ```
4. Click the **⚡ lightning bolt** button.
5. At the bottom you should see **3 green ticks** ✅. Done, you can close Workbench.

---

## Step 5: Get the project onto the laptop

**Easiest way (no Git needed):**
1. Go to **https://github.com/Regata3010/AdvayF1**
2. Click the green **Code** button → **Download ZIP**.
3. Open the ZIP to unzip it, and move the folder somewhere easy, like the **Desktop**.

**Or with Git** (if it's installed):
```bash
git clone https://github.com/Regata3010/AdvayF1.git
```

---

## Step 6: Start the demo 🏁

Open the project folder and **double-click**:
- **Mac:** `Start Demo.command`
- **Windows:** `Start Demo (Windows).bat`

The first time, it may say *"Setting up for the first time, please wait..."*. That's normal:
it is installing the MySQL connector for Python.

Then:
1. Log in with username **`admin`** and password **`admin123`**.
2. It will say **"The database is empty"** and ask to import the data. Type **`y`**.
3. Wait a few seconds. 3,038 real race results are loaded.
4. You're ready! See the **Quick demo** table in `README.md` for what to show.

From now on, just double-click the launcher each time. Steps 1–5 never need repeating.

---

## 🛠️ If something goes wrong

| What you see | What to do |
|---|---|
| **Mac:** *"cannot be opened because it is from an unidentified developer"* | **Right-click** `Start Demo.command` → **Open** → **Open**. You only need to do this once. |
| **Mac:** double-clicking opens a text editor or nothing happens | Open **Terminal**, type `chmod +x ` (with a space at the end), drag `Start Demo.command` into the Terminal window, press Enter. Then double-click again. |
| *"Could not connect to MySQL"* + **"Access denied"** | Step 4 wasn't done, or a line was mistyped. Do Step 4 again. |
| *"Could not connect to MySQL"* + **"Can't connect"** / **"Connection refused"** | MySQL isn't running. Do Step 3. |
| **Windows:** *"'python' is not recognized"* | Python was installed without ticking **"Add python.exe to PATH"**. Run the Python installer again → **Modify** → tick **Add Python to environment variables**. |
| *"Could not set up Python"* | The laptop needs internet the first time (to install the connector). Connect to Wi-Fi and try again. |
| Wrong login in the app | Username `admin`, password `admin123`. These are the **app's** login, not the MySQL root password. |
| Step 4 says *"Operation CREATE USER failed"* | The user already exists from an earlier try. That's fine, skip to Step 5. |

---

## ✅ Checklist before presenting

- [ ] MySQL is running (Step 3)
- [ ] Double-click the launcher and log in once to check it works
- [ ] The main menu shows `results: 3038`
- [ ] Laptop is charged and won't go to sleep mid-demo
- [ ] Terminal text is big enough for the audience: **⌘ +** on Mac, or **Ctrl + mouse wheel** on Windows
