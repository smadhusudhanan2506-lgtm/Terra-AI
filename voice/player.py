"""
TERRA AI - Native Windows Audio Player
Plays MP3 and WAV audio natively on Windows without external compiled dependencies.
"""

import os
import subprocess
from pathlib import Path

class AudioPlayer:
    """
    Plays audio files using Windows native APIs.
    """

    @staticmethod
    def play(file_path: str, block: bool = True):
        """Play an MP3 or WAV audio file."""
        return AudioPlayer.play_mp3(file_path, block=block)

    @staticmethod
    def play_mp3(file_path: str, block: bool = True):
        """
        Play an MP3 file using Windows Media Player command with timeout protection.
        """
        abs_path = os.path.abspath(file_path).replace("\\", "/")
        if not os.path.exists(abs_path):
            raise FileNotFoundError(f"Audio file not found: {abs_path}")

        # Robust PowerShell player with Dispatcher loop and timeout
        ps_script = f"""
        Add-Type -AssemblyName presentationCore
        $mediaPlayer = New-Object System.Windows.Media.MediaPlayer
        $mediaPlayer.Open('{abs_path}')
        Start-Sleep -Milliseconds 250
        $mediaPlayer.Play()
        $maxSeconds = 25
        $elapsed = 0
        while ($elapsed -lt $maxSeconds) {{
            Start-Sleep -Milliseconds 200
            $elapsed += 0.2
            if ($mediaPlayer.NaturalDuration.HasTimeSpan) {{
                $duration = $mediaPlayer.NaturalDuration.TimeSpan.TotalSeconds
                if ($mediaPlayer.Position.TotalSeconds -ge $duration -or $duration -eq 0) {{
                    break
                }}
            }}
        }}
        $mediaPlayer.Close()
        """
        
        try:
            cmd = ["powershell", "-NoProfile", "-NonInteractive", "-Command", ps_script]
            if block:
                subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=35)
            else:
                subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception as e:
            print(f"[!] Audio playback warning: {e}")
