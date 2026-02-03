# 📁 Python File Explorer (PFE)

A **desktop file explorer application** built with **Python** and **PyQt5**.  
This project provides a modern GUI to browse, navigate, and manage files and directories on your system, with support for search using the **Everything DLL** for Windows.

---

## 🧾 Features

- 🔹 Browse directories and files with a modern GUI  
- 🔹 Navigate back, forward, and to parent directories  
- 🔹 Select single or multiple files/folders with **Shift/Ctrl** keys  
- 🔹 Double-click to open files or folders  
- 🔹 Search files instantly using **Everything search integration**  
- 🔹 Keyboard navigation: WASD keys, Home/End, Backspace, F3, PageUp, and more  
- 🔹 Dynamic resizing and scrolling for large directories  
- 🔹 Supports file icons and automatic icon assignment  

---

## 🛠️ Technologies Used

| Technology | Purpose |
|------------|---------|
| Python     | Core programming language |
| PyQt5      | GUI framework for desktop applications |
| Everything64.dll | Fast file search integration on Windows |
| OS & Subprocess modules | File handling and system operations |

---

## 📌 How It Works

- Uses **PyQt5** to create a scrollable grid layout of files/folders  
- Each item is represented by a **HoverFrame** supporting selection and hover effects  
- Uses **Everything DLL** on Windows to perform high-speed searches  
- Handles keyboard shortcuts for navigation and selection  
- Supports opening files using the default system application or "Open With" dialog

---

## 🚀 How to Run

1. **Clone the repository**

```bash
git clone https://github.com/yousifneama/PFE-the-python-file-explorer.git
cd PFE-the-python-file-explorer
