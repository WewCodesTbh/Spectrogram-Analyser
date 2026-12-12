#VER 0.67.3

errors = False



try:
    import pyaudio
except ModuleNotFoundError:
    print("please install pyaudio")
    errors = True
try:
    import time
except ModuleNotFoundError:
    print("please install time")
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
    from tkinter import ttk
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
try:
    import os
except ModuleNotFoundError:
    print("please install os")
    errors = True
if errors:
    input("press enter to quit")
    quit()

RESOLUTION = 10 #resolution of spectrograms in ms




def pop_up(message, icon = "warning"):
    '''two types, warning is a yellow triangle warning sign, error is a red X'''
    messagebox.Message(master = root, **{"message" : message,
                       "title" : {"warning" : "Warning!", "error" : "Error!"}[icon],
                       "icon" : {"warning" : messagebox.WARNING, "error" : messagebox.ERROR}[icon],
                       "type" : messagebox.OK}).show()

def avg(arr):
    return sum(arr)/len(arr)


def load_settings():
    try:
        f = open("settings.txt")
        data = f.read();f.close()
        data = [i.replace(" ", "").replace("(", "").replace(")","").split(sep="=")[1] for i in data.split(sep="\n")]
        global RECORDING_FILE_NAME
        RECORDING_FILE_NAME = data[3]+".wav"
        global OFFSET_LIMIT
        global LOWER_LIMIT_RANGE
        global UPPER_LIMIT_RANGE
        global OVERWRITE
        OFFSET_LIMIT = int(data[0])
        data[1] = data[1].split(sep=",")
        data[2] = data[2].split(sep=",")
        LOWER_LIMIT_RANGE = [int(data[1][0]), int(data[1][1])]
        UPPER_LIMIT_RANGE = [int(data[2][0]), int(data[2][1])]
        OVERWRITE = {"false" : False, "true" : True}[data[4].lower()]
        try:
            offset_limit.config(to = OFFSET_LIMIT)
        except NameError:
            pass
        try:
            lower_display_limit.config(from_ = LOWER_LIMIT_RANGE[0], to = LOWER_LIMIT_RANGE[1])
        except NameError:
            pass
        try:
            upper_display_limit.config(from_ = UPPER_LIMIT_RANGE[0], to = UPPER_LIMIT_RANGE[1])
        except NameError:
            pass
        
    except FileNotFoundError:
        pop_up("settings.txt missing!", icon = "error")
    except (TypeError, ValueError, AttributeError):
        pop_up("An error occured loading settings, if this error persists redownload the default settings file", icon = "error")

load_settings()
    
def open_settings():
    os.startfile("settings.txt")
def gen_timestamp():
    t = time.localtime(time.time())[:6]
    return "{0}-{1}-{2} {3}.{4}.{5}.{6}".format(*t, str(round(time.time()-int(time.time()), 2))[2:])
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
            command = self.compare_streams
            )
        self.button_choose.grid(row = 0, column = 0, padx=10, pady=10)
        self.button_rec.grid(row = 0, column = 1, padx=10, pady=10)
        self.button_display.grid(row = 0, column = 2, padx=10, pady=10)
        self.recordings = []
        self.spectrograms = []

    def _update(self):
        while len(self.recordings) > 2:
            t = self.recordings[::-1]
            t.pop()
            self.recordings = t[::-1]
        while len(self.spectrograms) > 2:
            t = self.spectrograms[::-1]
            t.pop()
            self.spectrograms = t[::-1]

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

        self.stream = self.p.open(format=self.sample_format,
            channels=self.channels,
            rate=self.fs,
            frames_per_buffer=self.chunk,
            input=True)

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
        if OVERWRITE is False:
            name = "({0})".format(gen_timestamp())+self.filename
        else:
            name = self.filename
        self.recording = False
        self.button_rec.config(text="Record")
        self.record_thread.join()
        self.stream.stop_stream()
        self.stream.close()

        sample_width = self.p.get_sample_size(self.sample_format)
        self.p.terminate()

        with wave.open(name, 'wb') as wf:
            wf.setnchannels(self.channels)
            wf.setsampwidth(sample_width)
            wf.setframerate(self.fs)
            wf.writeframes(b''.join(self.frames))
        self.choose_file(name = name)
    def show_spectrogram(self, audio = RECORDING_FILE_NAME, new = False):
        y, sr = librosa.load(audio)
        stft = librosa.stft(y)
        hop_length = int(RESOLUTION/1000*sr)
        if not new:
            #create spectragram
            fig, ax = plt.subplots()
            img = librosa.display.specshow(stft, x_axis="time", y_axis="hz", vscale="dB", hop_length = hop_length)
            librosa.display.colorbar_db(img)
            try:
                ax.set_ylim(int(LOWER_LIMIT.get()), int(UPPER_LIMIT.get()))
            except ValueError:
                pop_up('''Error setting lower and upper limits.

Defaulting to 0Hz-5000Hz.''')
                ax.set_ylim(0, 5000)
        if new:
            fig, ax = plt.subplots()
            img = librosa.display.specshow(stft, x_axis="time", y_axis="hz", vscale="dB", hop_length = hop_length)
            librosa.display.colorbar_db(img)
            try:
                ax.set_ylim(int(LOWER_LIMIT.get()), int(UPPER_LIMIT.get()))
            except ValueError:
                pop_up('''Error setting lower and upper limits.

Defaulting to 0Hz-5000Hz.''')
                ax.set_ylim(0, 5000)
        x = img.get_array()
        self.spectrograms.append(x)
        self._update()
        plt.show()
    def compare_streams(self, chunk=1024):
        #offset is given in ms but each spectogram bucket is of width RESOLUTION ms
        try:
            a, b = self.spectrograms
        except ValueError:
            pop_up("Not enough recordings stored to compare!", icon = "error")
        sa, sb = a.shape, b.shape
        if sa[0] != sb[0]:
            pop_up(f"vertical dimensions of samples do not match: {sa[0]}, {sb[0]}", icon = "error")
            return None
        #offset the shorter clip and trim the longer clip
        if sa[1] < sb[1]:
            #can't just concat a big array of zeros at once because numpy is a crybaby
            a = np.pad(a, ((0, 0), (OFFSET.get()//RESOLUTION, 0)), mode='constant')
        else:
            b = np.pad(b, ((0, 0), (OFFSET.get()//RESOLUTION, 0)), mode='constant')
        #need to trim after offset
        sa, sb = a.shape, b.shape
        if sa[1] < sb[1]: #a is shorter than b
            b = b[:,:sa[1]] #trim b
        else: #b is shorter than a
            a = a[:,:sb[1]]
        #normalise both audio clips
        distr_a = [min([min(a[i]) for i in range(len(a))]),
                   max([max(a[i]) for i in range(len(a))]),
                   avg([avg(a[i]) for i in range(len(a))])]
        distr_b = [min([min(b[i]) for i in range(len(b))]),
                   max([max(b[i]) for i in range(len(b))]),
                   avg([avg(b[i]) for i in range(len(b))])]
        '''if distr_a[1]-distr_a[0] > distr_b[1]-distr_b[0]: #fix db range
            a *= (distr_b[1]-distr_b[0])/(distr_a[1]-distr_a[0])
            distr_a[0] = min([min(a[i]) for i in range(len(a))])
            print("re-scaling Sample 1 by {0}".format((distr_b[1]-distr_b[0])/(distr_a[1]-distr_a[0])))
        else:
            b *= (distr_a[1]-distr_a[0])/(distr_b[1]-distr_b[0])
            distr_b[0] = min([min(b[i]) for i in range(len(b))])
            print("re-scaling Sample 2 by {0}".format((distr_a[1]-distr_a[0])/(distr_b[1]-distr_b[0]))'''
        if distr_a[0] < distr_b[0]: #fix db offset
            a += distr_b[0]-distr_a[0]
        else:
            b += distr_a[0]-distr_b[0]
        print(f"normalised: {distr_a}, {distr_b}")
        diff = a-b
        fig, ax = plt.subplots()
        print("generating")
        img = librosa.display.specshow(diff.data, sr = "44100", hop_length = "1024")
        librosa.display.colorbar_db(img)
        plt.show()
        return diff
        

if __name__ == "__main__":
    root = tk.Tk()
    root.title("Voice Matcher v0.67.3")
    LOWER_LIMIT = tk.IntVar(value = 0)
    UPPER_LIMIT = tk.IntVar(value = 5000)
    OFFSET = tk.IntVar(value = 0)
    REFRESH_ICON = tk.PhotoImage(file = "refresh.png")
    REFRESH_ICON = REFRESH_ICON.subsample(13)

    instructions = tk.Label(master=root, text='''1. Select an audio file using "Base Audio"
2. Record your own audio to compare
3. Set the offset to align the two waveforms
4. Press "Compare" to generate a third spectrogram
    of the differences between the two recordings''', justify="left", anchor="w")
    instructions.grid(row=0, column=0, columnspan=2, sticky="w")

    line = ttk.Separator(root, orient="horizontal")
    line.grid(row=1, column=0, columnspan=2, sticky="ew", pady=5)

    recorder = AudioRecorder(root, filename = RECORDING_FILE_NAME)
    recorder.grid(row=2, column=0, columnspan=2, sticky="w")

    line = ttk.Separator(root, orient="horizontal")
    line.grid(row=3, column=0, columnspan=2, sticky="ew", pady=5)

    label_u = tk.Label(master=root, text="Upper Limit (Hz)")
    label_u.grid(row=4, column=0, sticky="w")
    upper_display_limit = tk.Scale(from_=500, to=12000, orient="horizontal", variable=UPPER_LIMIT, length=200)
    upper_display_limit.grid(row=4, column=1, sticky="w")

    label_l = tk.Label(master=root, text="Lower Limit (Hz)")
    label_l.grid(row=5, column=0, sticky="w")
    lower_display_limit = tk.Scale(from_=0, to=500, orient="horizontal", variable=LOWER_LIMIT, length=200)
    lower_display_limit.grid(row=5, column=1, sticky="w")

    label_o = tk.Label(master=root, text="Offset (ms)")
    label_o.grid(row=6, column=0, sticky="w")
    offset_limit = tk.Scale(from_=0, to=OFFSET_LIMIT, orient="horizontal", variable=OFFSET, length=200) #a bit buggy
    offset_limit.grid(row=6, column=1, sticky="w")

    line = ttk.Separator(root, orient="horizontal")
    line.grid(row=7, column=0, columnspan=2, sticky="ew", pady=5)

    s_b = tk.Button(root, text = "Open Settings", command = open_settings)
    r_b = tk.Button(root, image = REFRESH_ICON, command = load_settings)
    s_b.grid(row =8, column = 0, pady=5)
    r_b.grid(row =8, column = 1, sticky = "w", pady=5)
    line = ttk.Separator(root, orient="horizontal")
    line.grid(row=9, column=0, columnspan=2, sticky="ew", pady=5)
    root.grid_columnconfigure(1, weight=1)
    root.mainloop()


