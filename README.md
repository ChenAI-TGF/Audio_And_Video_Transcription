# Audio-Video to Subtitle Converter

A desktop application to convert audio/video files to SRT subtitle files using OpenAI's Whisper speech recognition model. The tool supports multiple formats, progress tracking, and traditional-to-simplified Chinese conversion.


![Main Window](screenshots/logo.png)

## Features

- Supports various audio/video formats (MP4, AVI, MOV, MKV, FLV, MP3, WAV, M4A, etc.)
- Multiple Whisper model options (tiny, base, small, medium, large) for balance between speed and accuracy
- Real-time progress tracking for audio extraction and transcription
- Estimated remaining time calculation
- Traditional Chinese to Simplified Chinese conversion
- SRT subtitle format output
- User-friendly GUI with progress bars and time displays
- Multi-threaded processing to prevent UI freezing


## Screenshots

![Main Window](screenshots/main_window.png)


## Installation

### Prerequisites
- Python 3.8 or higher
- FFmpeg (required for audio extraction, [download here](https://ffmpeg.org/download.html))

### Dependencies
Install required packages using pip:
```bash
pip install tkinter moviepy openai-whisper torch ffmpeg-python opencc-python-reimplemented
```


## Usage

1. **Run the application**
   ```bash
   python audio_video_to_subtitle.py
   ```

2. **Select a file**
   Click "选择文件" (Select File) to choose an audio/video file from your computer.

3. **Configure parameters**
   - Select a Whisper model (smaller models are faster but less accurate)
   - Adjust thread count (1-16) based on your system capabilities
   - Set temperature (0.0-1.0) for transcription randomness (lower = more deterministic)

4. **Start conversion**
   Click "开始转换" (Start Conversion) to begin the process:
   - First, the tool extracts audio from the input file (if it's a video)
   - Then, it transcribes the audio to text using the selected Whisper model
   - Progress bars show the status of each stage

5. **View and save results**
   - The recognized subtitles will be displayed in the preview area
   - Subtitles are automatically saved as an SRT file in the same directory as the input file with the same name


## Technical Details

- **Speech Recognition**: Uses OpenAI's Whisper model for accurate Chinese speech recognition
- **Audio Processing**: Uses MoviePy for extracting audio from video files
- **GUI Framework**: Built with Tkinter for cross-platform compatibility
- **Chinese Conversion**: Uses OpenCC for traditional to simplified Chinese conversion
- **Progress Tracking**: Implements custom progress updates for both audio extraction and transcription
- **Thread Management**: Uses separate threads for processing to keep the UI responsive


## Troubleshooting

- **FFmpeg Not Found**: Ensure FFmpeg is installed and added to your system PATH
- **Model Download Issues**: If Whisper models fail to download, check your internet connection or download them manually
- **Slow Processing**: Larger files and higher-quality models will take longer; try using a smaller model for faster results
- **Memory Issues**: The "large" model requires significant RAM; use smaller models on systems with limited memory


## License

This project is open-source under the MIT License. See the LICENSE file for details.


---

# 音视频转字幕工具

一个桌面应用程序，使用OpenAI的Whisper语音识别模型将音视频文件转换为SRT字幕文件。该工具支持多种格式、进度跟踪和繁简中文转换。


## 功能特点

- 支持多种音视频格式（MP4、AVI、MOV、MKV、FLV、MP3、WAV、M4A等）
- 多种Whisper模型选项（tiny、base、small、medium、large），可在速度和准确性之间平衡
- 实时跟踪音频提取和转录进度
- 计算预计剩余时间
- 支持繁体中文转简体中文
- 输出SRT字幕格式
- 带进度条和时间显示的友好图形界面
- 多线程处理，防止界面卡顿


## 截图

![主窗口](screenshots/main_window.png)


## 安装说明

### 前置要求
- Python 3.8 或更高版本
- FFmpeg（音频提取所需，[下载地址](https://ffmpeg.org/download.html)）

### 依赖包安装
使用pip安装所需包：
```bash
pip install tkinter moviepy openai-whisper torch ffmpeg-python opencc-python-reimplemented
```


## 使用方法

1. **运行应用程序**
   ```bash
   python audio_video_to_subtitle.py
   ```

2. **选择文件**
   点击"选择文件"按钮，从电脑中选择一个音视频文件。

3. **配置参数**
   - 选择Whisper模型（较小的模型速度更快但准确性较低）
   - 根据系统性能调整线程数（1-16）
   - 设置温度值（0.0-1.0）控制转录随机性（值越低越确定）

4. **开始转换**
   点击"开始转换"按钮启动处理过程：
   - 首先，工具会从输入文件中提取音频（如果是视频文件）
   - 然后，使用选定的Whisper模型将音频转录为文本
   - 进度条会显示每个阶段的状态

5. **查看和保存结果**
   - 识别的字幕会显示在预览区域
   - 字幕会自动保存为SRT文件，与输入文件同目录且同名


## 技术细节

- **语音识别**：使用OpenAI的Whisper模型进行高精度中文语音识别
- **音频处理**：使用MoviePy从视频文件中提取音频
- **GUI框架**：基于Tkinter构建，支持跨平台运行
- **中文转换**：使用OpenCC实现繁体中文到简体中文的转换
- **进度跟踪**：实现自定义进度更新，同时跟踪音频提取和转录过程
- **线程管理**：使用独立线程处理任务，保持界面响应流畅


## 常见问题解决

- **找不到FFmpeg**：确保已安装FFmpeg并添加到系统PATH
- **模型下载问题**：如果Whisper模型下载失败，请检查网络连接或手动下载
- **处理速度慢**：较大的文件和高质量模型会耗时更长；尝试使用较小的模型以加快速度
- **内存问题**："large"模型需要大量内存；在内存有限的系统上使用较小的模型


## 许可证

本项目基于MIT许可证开源。详情请参见LICENSE文件。