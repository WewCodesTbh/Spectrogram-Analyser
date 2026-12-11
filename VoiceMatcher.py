#VER 0.67

errors = False
try:
    import pyaudio
except ModuleNotFoundError:
    print("please install pyaudio")
    errors = True
try:
    import wave
except ModuleNotFoundError:
    print("please install wave")
    errors = True
try:
    import soundfile as sf
except ModuleNotFoundError:
    print("please install soundfile")
    errors = True
try:
    import numpy as np
except ModuleNotFoundError:
    print("please install numpy")
    errors = True
try:
    import librosa
except ModuleNotFoundError:
    print("please install librosa")
    errors = True
try:
    import matplotlib.pyplot as plt
except ModuleNotFoundError:
    print("please install matplotlib")
    errors = True
try:
    import io
except ModuleNotFoundError:
    print("please install io")
    errors = True
try:
    import tkinter as tk
    from tkinter import messagebox
    import tkinter.filedialog
except ModuleNotFoundError:
    print("please install tkinter")
    errors = True
try:
    import threading
except ModuleNotFoundError:
    print("please install threading")
    errors = True
if errors:
    input("press enter to quit")
    quit()

def pop_up(message, icon = "warning"):
    '''two types, warning is a yellow triangle warning sign, error is a red X'''
    messagebox.Message(master = root, **{"message" : message,
                       "title" : {"warning" : "Warning!", "error" : "Error!"}[icon],
                       "icon" : {"warning" : messagebox.WARNING, "error" : messagebox.ERROR}[icon],
                       "type" : messagebox.OK}).show()



class AudioRecorder(tk.Frame):
    def __init__(self, parent, filename="output.wav",
                 sample_format=pyaudio.paInt16,
                 channels=1, fs=44100, chunk=1024):

        super().__init__(parent)

        self.filename = filename
        self.sample_format = sample_format
        self.channels = channels
        self.fs = fs
        self.chunk = chunk

        self.recording = False
        self.frames = []

        self.button_choose = tk.Button(
            self,
            text="Base Audio",
            command=self.choose_file
        )
        self.button_rec = tk.Button(
            self,
            text="Record",
            command=self.toggle_recording
        )
        self.button_display = tk.Button(
            self,
            text="Compare",
            command = None
            )
        self.button_choose.pack(padx=10, pady=10, side = "left")
        self.button_rec.pack(padx=10, pady=10, side = "left")
        self.button_display.pack(padx=10, pady=10, side = "left")
        self.recordings = []

    def _update(self):
        while len(self.recordings) > 2:
            t = self.recordings[::-1]
            t.pop()
            self.recordings = t[::-1]

    def toggle_recording(self):
        if not self.recording:
            self.start_recording()
        else:
            self.stop_recording()

    def start_recording(self):
        self.recording = True
        self.frames = []

        self.button_rec.config(text="Stop")

        self.record_thread = threading.Thread(
            target=self.record,
            daemon=True
        )
        self.record_thread.start()

    def record(self):
        self.p = pyaudio.PyAudio()
        print("Recording")

        self.stream = self.p.open(
            format=self.sample_format,
            channels=self.channels,
            rate=self.fs,
            frames_per_buffer=self.chunk,
            input=True
        )

        while self.recording:
            try:
                data = self.stream.read(
                    self.chunk,
                    exception_on_overflow=False
                )
                self.frames.append(data)
            except Exception as e:
                print("Recording error:", e)
                break
        
    def choose_file(self, name = None):
        if name is None:
            self.opened_file = tk.filedialog.askopenfile().name
        else:
            self.opened_file = name
        audio, samplerate = sf.read(self.opened_file,dtype="int16")
        if audio.ndim == 1:
            channels = 1
        else:
            channels = audio.shape[1]
        raw_data = audio.tobytes()
        buffer = io.BytesIO()
        with wave.open(buffer, 'wb') as wf:
            wf.setnchannels(channels)
            wf.setsampwidth(2)
            wf.setframerate(samplerate)
            wf.writeframes(raw_data)

        buffer.seek(0)
        frames = []
        with wave.open(buffer, "rb") as wf:
            chunk = 1024
            while True:
                data = wf.readframes(chunk)
                if not data:
                    break
                frames.append(data)
            self.recordings.append(frames)
        self.show_spectrogram(audio = self.opened_file)
        self._update()

    def stop_recording(self):
        self.recording = False
        self.button_rec.config(text="Record")

        # Wait for the recording thread to finish
        self.record_thread.join()

        # Stop and close the stream
        self.stream.stop_stream()
        self.stream.close()

        # Terminate PortAudio
        sample_width = self.p.get_sample_size(self.sample_format)
        self.p.terminate()

        print("Finished recording")

        # Save the recorded data
        with wave.open(self.filename, 'wb') as wf:
            wf.setnchannels(self.channels)
            wf.setsampwidth(sample_width)
            wf.setframerate(self.fs)
            wf.writeframes(b''.join(self.frames))

        print(f"Saved recording to {self.filename}")
        self.choose_file(name = self.filename)
                
    def show_spectrogram(self, audio = "output.wav", new = False):
        y, sr = librosa.load(audio)
        stft = librosa.stft(y)
        if not new:
            #create spectragram
            fig, ax = plt.subplots()
            img = librosa.display.specshow(stft, x_axis="time", y_axis="hz", vscale="dB")
            librosa.display.colorbar_db(img)
            try:
                ax.set_ylim(int(LOWER_LIMIT.get()), int(UPPER_LIMIT.get()))
            except ValueError:
                pop_up('''Error setting lower and upper limits.

Defaulting to 0Hz-5000Hz.''')
                ax.set_ylim(0, 5000)
        if new:
            fig, ax = plt.subplots()
            img = librosa.display.specshow(stft, x_axis="time", y_axis="hz", vscale="dB")
            librosa.display.colorbar_db(img)
            try:
                ax.set_ylim(int(LOWER_LIMIT.get()), int(UPPER_LIMIT.get()))
            except ValueError:
                pop_up('''Error setting lower and upper limits.

Defaulting to 0Hz-5000Hz.''')
        self._update()
        plt.show()
    def compare_streams(self, chunk=1024):
        wf1 = wave.open(self.recordings[0], 'rb')
        wf2 = wave.open(self.recordings[1], 'rb')

        # Check compatibility
        if (wf1.getframerate() != wf2.getframerate() or
            wf1.getnchannels() != wf2.getnchannels() or
            wf1.getsampwidth() != wf2.getsampwidth()):
            raise ValueError("Audio streams must have matching formats")

        differences = []

        while True:

            data1 = wf1.readframes(chunk)
            data2 = wf2.readframes(chunk)

            if not data1 or not data2:
                break

            # Convert PCM data into numpy arrays
            audio1 = np.frombuffer(data1, dtype=np.int16)
            audio2 = np.frombuffer(data2, dtype=np.int16)

            # Calculate difference
            difference = audio1.astype(np.int32) - audio2.astype(np.int32)

            differences.append(difference)

        wf1.close()
        wf2.close()

        return np.concatenate(differences)
        


# Example usage
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Voice Matcher v0.67")
    LOWER_LIMIT = tk.IntVar(value = 0)
    UPPER_LIMIT = tk.IntVar(value = 5000)
    instructions = tk.Label(master = root, text =
                            '''1. Select an audio file using "Base Audio"
2. Record your own audio to compare
3. Press "Compare" to generate a third spectrogram of
   the differences between the two recordings''',
                            justify = "left", anchor = "w")
    instructions.pack()
    recorder = AudioRecorder(root)
    recorder.pack(anchor = "w")
    upper_display_limit = tk.Scale(from_ = 500, to = 20000, orient = "horizontal", variable = UPPER_LIMIT, length = 200)
    upper_display_limit.pack(anchor = "w")
    lower_display_limit = tk.Scale(from_ = 0, to = 500, orient = "horizontal", variable = LOWER_LIMIT, length = 200)
    lower_display_limit.pack(anchor = "w")

    root.mainloop()


