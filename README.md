# 番茄时钟 (Pomodoro Timer)

桌面番茄工作法计时器，单文件无依赖，双击即用。

## 使用

1. 运行 `dist/pomodoro-timer.exe`
2. 点击 MODE 切换：专注 / 短休息 / 长休息
3. 点击 ▶ START 开始计时
4. 关闭窗口时确认退出

## 项目结构

```
pomodoro-timer/
├── README.md
├── dist/pomodoro-timer.exe  (11MB)
└── src/main.py              (单文件，~230行)
```

## 构建

```bash
pip install pyinstaller
cd pomodoro-timer
pyinstaller --name pomodoro-timer --windowed --onefile src/main.py
```