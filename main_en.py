import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
from moviepy import VideoFileClip
import whisper
import threading
import time
from datetime import datetime, timedelta
from typing import Optional
import math

# Global variables for controlling progress and threads
audio_convert_progress = 0.0
transcribe_progress = 0.0
is_running = False

class AudioVideoToSubtitle:
    def __init__(self, root):
        self.root = root
        self.root.title("Audio/Video to Subtitle Tool")
        self.root.geometry("900x650")  # Expand window to accommodate time display
        
        # Time tracking variables
        self.total_start_time = None  # Total processing start time
        self.audio_start_time = None  # Audio conversion start time
        self.transcribe_start_time = None  # Subtitle recognition start time
        self.time_update_id = None  # Time update timer ID
        
        # Initialize model
        self.model = None
        self.model_path = None
        
        self.init_ui()

    def init_ui(self):
        # 1. File selection area
        file_frame = ttk.LabelFrame(self.root, text="File Settings")
        file_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.file_path_var = tk.StringVar()
        ttk.Entry(file_frame, textvariable=self.file_path_var, width=70).pack(side=tk.LEFT, padx=5, pady=5)
        ttk.Button(file_frame, text="Select File", command=self.select_file).pack(side=tk.LEFT, padx=5, pady=5)

        # 2. Speed adjustment parameters area
        param_frame = ttk.LabelFrame(self.root, text="Speed Adjustment Parameters")
        param_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(param_frame, text="Model Selection:").pack(side=tk.LEFT, padx=5, pady=5)
        self.model_var = tk.StringVar(value="base")
        model_options = ["tiny", "base", "small", "medium", "large"]
        ttk.Combobox(param_frame, textvariable=self.model_var, values=model_options, width=10).pack(side=tk.LEFT, padx=5, pady=5)
        
        ttk.Label(param_frame, text="Number of Threads:").pack(side=tk.LEFT, padx=5, pady=5)
        self.thread_var = tk.IntVar(value=4)
        ttk.Spinbox(param_frame, from_=1, to=16, textvariable=self.thread_var, width=5).pack(side=tk.LEFT, padx=5, pady=5)
        
        ttk.Label(param_frame, text="Temperature Value:").pack(side=tk.LEFT, padx=5, pady=5)
        self.temp_var = tk.DoubleVar(value=0.0)
        ttk.Spinbox(param_frame, from_=0.0, to=1.0, increment=0.1, textvariable=self.temp_var, width=5).pack(side=tk.LEFT, padx=5, pady=5)

        # 3. Progress bar and time display area
        progress_frame = ttk.LabelFrame(self.root, text="Processing Progress & Time")
        progress_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Audio/video to audio progress bar
        ttk.Label(progress_frame, text="Audio/Video to Audio:").pack(side=tk.LEFT, padx=5)
        self.audio_progress = ttk.Progressbar(progress_frame, orient=tk.HORIZONTAL, length=300, mode='determinate')
        self.audio_progress.pack(side=tk.LEFT, padx=5, pady=5)
        self.audio_progress_label = ttk.Label(progress_frame, text="0%")
        self.audio_progress_label.pack(side=tk.LEFT, padx=5)
        
        # Subtitle recognition progress bar
        ttk.Label(progress_frame, text="Subtitle Recognition:").pack(side=tk.LEFT, padx=5)
        self.transcribe_progress = ttk.Progressbar(progress_frame, orient=tk.HORIZONTAL, length=300, mode='determinate')
        self.transcribe_progress.pack(side=tk.LEFT, padx=5, pady=5)
        self.transcribe_progress_label = ttk.Label(progress_frame, text="0%")
        self.transcribe_progress_label.pack(side=tk.LEFT, padx=5)

        # Time display area
        time_frame = ttk.LabelFrame(self.root, text="Time Information")
        time_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.elapsed_time_var = tk.StringVar(value="Elapsed Time: 00:00:00")
        ttk.Label(time_frame, textvariable=self.elapsed_time_var).pack(side=tk.LEFT, padx=20, pady=5)
        
        self.estimated_time_var = tk.StringVar(value="Estimated Remaining Time: --:--:--")
        ttk.Label(time_frame, textvariable=self.estimated_time_var).pack(side=tk.LEFT, padx=20, pady=5)

        # 4. Control button area
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(pady=10)
        
        self.start_btn = ttk.Button(btn_frame, text="Start Conversion", command=self.start_convert)
        self.start_btn.pack(side=tk.LEFT, padx=10)
        self.stop_btn = ttk.Button(btn_frame, text="Stop Conversion", command=self.stop_convert, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=10)

        # 5. Result display area
        result_frame = ttk.LabelFrame(self.root, text="Recognition Result Preview")
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.result_text = tk.Text(result_frame, height=15)
        scrollbar = ttk.Scrollbar(result_frame, command=self.result_text.yview)
        self.result_text.configure(yscrollcommand=scrollbar.set)
        self.result_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)

    def select_file(self):
        """Select audio/video file"""
        file_types = [
            ("Audio/Video Files", "*.mp4 *.avi *.mov *.mkv *.flv *.mp3 *.wav *.m4a"),
            ("All Files", "*.*")
        ]
        file_path = filedialog.askopenfilename(filetypes=file_types)
        if file_path:
            self.file_path_var.set(file_path)

    def update_audio_progress(self, value: float):
        """Update audio conversion progress bar"""
        global audio_convert_progress
        audio_convert_progress = min(value, 100.0)
        self.audio_progress["value"] = audio_convert_progress
        self.audio_progress_label.config(text=f"{int(audio_convert_progress)}%")
        self.root.update_idletasks()

    def update_transcribe_progress(self, value: float):
        """Update subtitle recognition progress bar"""
        global transcribe_progress
        transcribe_progress = min(value, 100.0)
        self.transcribe_progress["value"] = transcribe_progress
        self.transcribe_progress_label.config(text=f"{int(transcribe_progress)}%")
        self.root.update_idletasks()

    def format_time_display(self, seconds: float) -> str:
        """Format seconds into hours:minutes:seconds display"""
        hours, remainder = divmod(int(seconds), 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"

    def update_time_display(self):
        """Update time display information"""
        if not is_running or not self.total_start_time:
            return

        # Calculate elapsed time
        elapsed_seconds = (datetime.now() - self.total_start_time).total_seconds()
        self.elapsed_time_var.set(f"Elapsed Time: {self.format_time_display(elapsed_seconds)}")

        # Calculate estimated remaining time
        try:
            if audio_convert_progress < 100:
                # Audio conversion phase
                if self.audio_start_time and audio_convert_progress > 0:
                    audio_elapsed = (datetime.now() - self.audio_start_time).total_seconds()
                    total_audio_estimated = audio_elapsed / (audio_convert_progress / 100)
                    audio_remaining = total_audio_estimated - audio_elapsed
                    
                    # Assume transcription time is similar to audio time (simple estimation)
                    total_estimated = total_audio_estimated * 2
                    remaining = total_estimated - elapsed_seconds
                    self.estimated_time_var.set(f"Estimated Remaining Time: {self.format_time_display(remaining)}")
            else:
                # Subtitle recognition phase
                if self.transcribe_start_time and transcribe_progress > 0 and transcribe_progress < 100:
                    transcribe_elapsed = (datetime.now() - self.transcribe_start_time).total_seconds()
                    total_transcribe_estimated = transcribe_elapsed / (transcribe_progress / 100)
                    transcribe_remaining = total_transcribe_estimated - transcribe_elapsed
                    self.estimated_time_var.set(f"Estimated Remaining Time: {self.format_time_display(transcribe_remaining)}")
                elif transcribe_progress >= 100:
                    self.estimated_time_var.set(f"Estimated Remaining Time: 00:00:00")
        except (ZeroDivisionError, Exception):
            self.estimated_time_var.set(f"Estimated Remaining Time: Calculating...")

        # Continue定时更新
        self.time_update_id = self.root.after(1000, self.update_time_display)

    def video_to_audio(self, video_path: str, audio_path: str) -> bool:
        """Convert audio/video to audio with progress update"""
        try:
            with VideoFileClip(video_path) as video:
                total_duration = video.duration
                audio = video.audio

                # Record audio conversion start time
                self.audio_start_time = datetime.now()
                
                # Write audio file
                audio.write_audiofile(audio_path, logger=None)
                # Force progress to 100%
                self.update_audio_progress(100.0)
            return True
        except Exception as e:
            messagebox.showerror("Error", f"Failed to convert audio/video to audio: {str(e)}")
            return False

    def load_whisper_model(self) -> Optional[whisper.Whisper]:
        """Load whisper model"""
        try:
            model_name = self.model_var.get()
            self.update_transcribe_progress(10)
            model = whisper.load_model(model_name, device="cpu") 
            self.update_transcribe_progress(20)
            return model
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load model: {str(e)}")
            return None

    def transcribe_audio(self, audio_path: str) -> Optional[dict]:
        """Convert audio to subtitles with progress update"""
        global is_running
        self.model = self.load_whisper_model()
        if not self.model or not is_running:
            return None

        try:
            # Record subtitle recognition start time
            self.transcribe_start_time = datetime.now()
            
            # Segment recognition to simulate progress
            self.update_transcribe_progress(30)
            result = self.model.transcribe(
                audio_path,
                language="en",  # Changed to English
                temperature=self.temp_var.get(),
            )
            self.update_transcribe_progress(80)
            
            if not is_running:
                return None
            
            self.update_transcribe_progress(100)
            return result
        except Exception as e:
            messagebox.showerror("Error", f"Failed to recognize subtitles: {str(e)}")
            return None

    def format_srt(self, result: dict) -> str:
        """Format recognition results into SRT subtitle format"""
        srt_content = ""
        for i, segment in enumerate(result["segments"], 1):
            start = self.format_time(segment["start"])
            end = self.format_time(segment["end"])
            text = segment["text"].strip()  # Removed traditional-simplified conversion
            srt_content += f"{i}\n{start} --> {end}\n{text}\n\n"
        return srt_content

    @staticmethod
    def format_time(seconds: float) -> str:
        """Format seconds into SRT time format (hh:mm:ss,fff)"""
        hours = math.floor(seconds / 3600)
        minutes = math.floor((seconds % 3600) / 60)
        secs = math.floor(seconds % 60)
        millis = math.floor((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

    def save_subtitle(self, srt_content: str, input_path: str):
        """Save subtitle file"""
        save_path = os.path.splitext(input_path)[0] + ".srt"
        try:
            with open(save_path, "w", encoding="utf-8") as f:
                f.write(srt_content)
            messagebox.showinfo("Success", f"Subtitle saved to:\n{save_path}")
            return save_path
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save subtitle: {str(e)}")
            return None

    def convert_thread(self):
        """Conversion thread (to avoid UI freezing)"""
        global is_running
        is_running = True
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        
        # Reset progress and time
        self.update_audio_progress(0.0)
        self.update_transcribe_progress(0.0)
        self.result_text.delete(1.0, tk.END)
        self.total_start_time = datetime.now()
        self.audio_start_time = None
        self.transcribe_start_time = None
        
        # Start time update
        self.root.after(0, self.update_time_display)

        input_path = self.file_path_var.get()
        if not os.path.exists(input_path):
            messagebox.showwarning("Warning", "Please select a valid audio/video file!")
            self.reset_ui()
            return

        # Temporary audio file path
        temp_audio = "temp_audio.wav"
        try:
            # Step 1: Convert audio/video to audio
            if not is_running:
                return
            if input_path.lower().endswith(("mp3", "wav", "m4a")):
                # Already an audio file, skip conversion
                self.update_audio_progress(100.0)
                audio_path = input_path
                self.audio_start_time = datetime.now()  # Mark audio processing completion time
            else:
                if not self.video_to_audio(input_path, temp_audio):
                    return
                audio_path = temp_audio

            # Step 2: Convert audio to subtitles
            if not is_running:
                return
            result = self.transcribe_audio(audio_path)
            if not result or not is_running:
                return

            # Step 3: Format and display results
            srt_content = self.format_srt(result)
            self.result_text.insert(1.0, srt_content)

            # Step 4: Save subtitle
            self.save_subtitle(srt_content, input_path)

        finally:
            # Clean up temporary files
            if os.path.exists(temp_audio) and not input_path.lower().endswith(("mp3", "wav", "m4a")):
                os.remove(temp_audio)
            self.reset_ui()

    def start_convert(self):
        """Start conversion thread"""
        thread = threading.Thread(target=self.convert_thread, daemon=True)
        thread.start()

    def stop_convert(self):
        """Stop conversion"""
        global is_running
        is_running = False
        self.stop_btn.config(state=tk.DISABLED)
        self.result_text.insert(tk.END, "\n\nConversion stopped!")

    def reset_ui(self):
        """Reset UI state"""
        global is_running
        is_running = False
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        
        # Stop time update
        if self.time_update_id:
            self.root.after_cancel(self.time_update_id)
            self.time_update_id = None
        
        # Reset time display
        self.elapsed_time_var.set("Elapsed Time: 00:00:00")
        self.estimated_time_var.set("Estimated Remaining Time: --:--:--")

if __name__ == "__main__":
    # Prompt for installing dependencies
    try:
        import torch
    except ImportError as e:
        missing = str(e).split("'")[1]
        messagebox.showwarning("Prompt", f"Please install dependencies first:\npip install torch moviepy openai-whisper ffmpeg-python")
        exit()

    root = tk.Tk()
    app = AudioVideoToSubtitle(root)
    root.mainloop()