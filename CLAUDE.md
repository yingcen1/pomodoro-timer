# pomodoro-timer

番茄时钟桌面应用 — Python tkinter 单文件实现。

## 语言
- 对话用中文
- 代码注释、命名、文档用英文
- 技术术语保持原文

## Git
- 远程仓库: https://github.com/yingcen1/pomodoro-timer (HTTPS + Token)
- 默认分支: `main`

## 构建

```bash
cd pomodoro-timer
pyinstaller --name pomodoro-timer --windowed --onefile src/main.py
```

生成 exe 到 `dist/pomodoro-timer.exe`。

## 架构

### 单文件结构

`src/main.py` 是唯一源文件，约 230 行，分三部分：

1. **PomodoroTimer 类** — 纯逻辑，无 UI 依赖
   - 状态机：`idle` → `running` → `paused`
   - 三种阶段：work(25m) / short_break(5m) / long_break(15m)
   - 每 4 个工作阶段触发一次长休息
   - `tick()` 每秒调用一次，返回 False 时阶段结束
   - `select_phase(phase)` 切换并重置倒计时
   - `reset()` 归零到工作阶段

2. **App 类** — tkinter 界面
   - 320×420 不可调窗口
   - 顶部 MODE 切换按钮（专注/短休息/长休息）
   - 中间 Canvas 画圆形进度条 + 时间文字
   - 底部 START / RESET 按钮
   - `_loop()` 通过 `root.after(1000, ...)` 实现每秒更新
   - 关闭窗口弹出确认框

3. **入口** — `if __name__ == "__main__": App().run()`

### 颜色常量字典 `C`
集中管理颜色（16进制），按用途索引：work / short_break / long_break / text / muted / bg / btn / accent

## 关键依赖
- 仅 Python 标准库：tkinter, enum, os, sys
- 构建依赖：pyinstaller（可选，仅用于打包 exe）

## 注意事项
- 项目无测试框架
- tkinter 的 `after` 方法是计时循环的核心，不要替换为 `time.sleep`
- 颜色在 `C` 字典中定义，修改即可换主题
- PyInstaller 打包时需 `--windowed` 避免控制台窗口
