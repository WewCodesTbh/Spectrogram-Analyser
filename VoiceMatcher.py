#VER 0.67.9


####
# SMART INSTALLER!
####

modules = [("importlib", "importlib"),
           ("winsound", "winsound"),
           ("pyaudio", "pyaudio"),
           ("time", "time"),
           ("wave", "wave"),
           ("soundfile", "sf"),
           ("numpy", "np"),
           ("librosa", "librosa"),
           ("matplotlib.pyplot", "plt", "matplotlib"),
           ("io", "io"),
           ("tkinter", "tk"),
           ("threading", "threading"),
           ("scipy", "scipy")]

imported_modules = dict()

try:
    import importlib
except ModuleNotFoundError:
    print("importlib package missing")
    input("press enter to exit")
    quit()
try:
    import subprocess
except ModuleNotFoundError:
    print("importlib package missing")
    input("press enter to exit")
    quit()
try:
    import os
except ModuleNotFoundError:
    print("importlib package missing")
    input("press enter to exit")
    quit()
try:
    import sys
except ModuleNotFoundError:
    print("importlib package missing")
    input("press enter to exit")
    quit()

def import_list(modules):
    '''Imports a list of tuples (module name, aliais) and returns all modules
that fail to import, if you don't wish to use an aliais simply include the
module name.

Returns True if all modules import without issue, false otherwise'''
    failed_imports = []
    failed_import_names = []
    for i in modules:
        try:
            module, name = [i[0], i[1]]
        except IndexError: #if no alias is specified
            module = i
            name = module
        try:
            globals()[name] = importlib.import_module(module)
            imported_modules[name] = module
        except ModuleNotFoundError:
            failed_imports.append(i)
            failed_import_names.append(module)
    if failed_imports:
        print(f"The following modules failed to import {failed_import_names}")
        return False, failed_imports
    return True, failed_imports #flag to determine if all modules succesfully imported

def import_and_install(modules, install = None):
    '''Runs import_list and automatically installs missing modules
       if the install name is different to the module name (e.g. Pillow and PIL)
       then you can add the install name as a third component in the tuple
       Install being None prompts the user to chose to install, False doesn't install, True force installs'''
    _, failed_imports = import_list(modules)
    if failed_imports:
        try:
            if install is None:
                install = {"y" : True, "n" : False}[input("Would you like to install the missing modules? (y/n)").lower()[0]]
        except (IndexError, KeyError):
            return False, [], "invalid selection"
        if not install:
            return False, [], "no selected"
        failed_installs = []
        for i in failed_imports:
            if type(i) == str:
                module, name, install_name = [i]*3
            else:
                try:
                    module, name, install_name = i
                except ValueError:
                    try:
                        module, name, install_name = [i[0], i[1], i[0]]
                    except IndexError:
                        try:
                            module, name, install_name = [i[0]]*3
                        except:
                            failed_installs.append(install_name)
            res = subprocess.run([sys.executable, "-m", "pip", "install", install_name])
            if res.returncode:
                failed_installs.append(install_name)
        if failed_installs:
            print(f"Failed to install {failed_installs}")
            return False, failed_installs, "failed installs"
        else:
            print("Installed all packages successfully, reattempting to import")
            _, failed_imports = import_list(modules)
            if not failed_imports:
                return True, [], "installed"
            if failed_imports:
                print(f"Unable to import {failed_imports}")
                try:
                    retry = {"y" : True, "n" : False}[input("Retry? (y/n)").lower()[0]]
                except (IndexError, KeyError):
                    return False, failed_imports, "failed installs, invalid retry selection"
                if not retry:
                    return False, failed_imports, "failed installs"
                import_and_install(failed_imports, True)
     
    return True, [], "loaded"

res, _, _ = import_and_install(modules)
if not res:
    input("press enter to exit")
    quit()
if res:
    print("succesfully loaded")

####
# APPLICATION!
####


from tkinter import ttk
from tkinter import messagebox
import tkinter.filedialog

RESOLUTION = 10 #resolution of spectrograms in ms
AUDIO_LIMIT = 2 #number of audio files to store
COLOUR1 = "#F2F0B3"
COLOUR2 = "#C2C093"
COLOUR3 = "#877A5A"



def pop_up(message, icon = "warning"):
    try:
        '''two types, warning is a yellow triangle warning sign, error is a red X'''
        messagebox.Message(master = root, **{"message" : message,
                       "title" : {"warning" : "Warning!", "error" : "Error!"}[icon],
                       "icon" : {"warning" : messagebox.WARNING, "error" : messagebox.ERROR}[icon],
                       "type" : messagebox.OK}).show()
    except:
        print("Failed to load a pop up - something has gone very wrong!")

def avg(arr):
    return sum(arr)/len(arr)

def wav_length(filename):
    with wave.open(filename, "rb") as wav:
        return wav.getnframes()/wav.getframerate()

playback_after_id = None

def play_wav(filename):
    global playback_after_id
    if filename[::-1][:3][::-1] != "wav":
        pop_up("Sorry, only .wav playback is currently supported!", "error")
        stop_wav()
        return None

    stop_wav(False)

    duration = wav_length(filename)

    winsound.PlaySound(
        filename,
        winsound.SND_FILENAME | winsound.SND_ASYNC
    )

    playback_after_id = root.after(
        int(duration * 1000),
        stop_callback
    )

def stop_callback():
    global playback_after_id
    playback_after_id = None
    # Put any code you want executed when playback finishes here.
    p_b.configure(image = PLAY_ICON, command = _play_wav)

def stop_wav(icon_update = True):
    global playback_after_id

    winsound.PlaySound(None, 0)

    if playback_after_id is not None:
        root.after_cancel(playback_after_id)
        playback_after_id = None
    if icon_update:
        p_b.configure(image = PLAY_ICON, command = _play_wav)

def _play_wav():
    if recorder.filenames[PLAYBACK_SEL.get()] == "":
        pop_up(["Audio has not been loaded yet!", "Nothing has been recorded yet!"][PLAYBACK_SEL.get()])
        return None
    try:
        p_b.configure(image = STOP_ICON, command = stop_wav)
        play_wav(recorder.filenames[PLAYBACK_SEL.get()])
    except IndexError:
        try:
            pop_up(["Audio has not been loaded yet!", "Nothing has been recorded yet!"][PLAYBACK_SEL.get()])
        except IndexError:
            pop_up("Audio {0} has not yet been recorded/selected!".format(PLAYBACK_SEL.get()+1))
        stop_wav()
    except FileNotFoundError:
        pop_up(f"Could not find {recorder.filenames[PLAYBACK_SEL.get()]}", icon = "error")
        stop_wav()
    except Exception as e:
        pop_up(f'''A Strange Error occured:
{e}''', icon = "error")
        stop_wav()
        raise Exception

def delete_recordings():
    path = os.listdir("recordings/")
    n = 0
    if messagebox.askyesno(title = "Are you sure?", message = "Are you sure you want to delete all stored recordings?"):
        for recording in path:
            if recording.endswith(".wav"):
                n += 1
                os.remove(f"recordings/{recording}")
        recorder.recordings[1] = 0
        recorder.filenames[1] = ""
        recorder.spectrograms[1] = ""
        pop_up("Deleted {0} files.".format(n))
        
def close_spectragrams():
    if messagebox.askyesno(title = "Are you sure?", message = "Are you sure you want to close all spectrograms?"):
        plt.close('all')
    

def load_settings():
    try:
        f = open("settings.txt")
        data = f.read();f.close()
        data = [i.replace(" ", "").replace("(", "").replace(")","").split(sep="=")[1] for i in data.split(sep="\n") if i != ""]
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
    except (TypeError, ValueError, AttributeError, KeyError):
        pop_up("An error occured loading settings, if this error persists redownload the default settings file.", icon = "error")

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

        self.button_choose = tk.Button(self,
            text="Load Audio",
            command=self.choose_file)
        self.button_rec = tk.Button(self,
            text="Record",
            command=self.toggle_recording)
        self.button_display = tk.Button(self,
            text="Compare",
            command = self.compare_streams )
        self.button_delete = tk.Button(
            self,
            image = DELETE_ICON,
            command = delete_recordings)
        self.button_choose.grid(row = 0, column = 0, padx=10, pady=10)
        self.button_rec.grid(row = 0, column = 1, padx=10, pady=10)
        self.button_display.grid(row = 0, column = 2, padx=10, pady=10)
        self.button_delete.grid(row = 0, column = 3, padx=10, pady=10)
        self.recordings = [0,0]
        self.spectrograms = ["",""]
        self.filenames = ["", ""]

    def _update(self):
        while len(self.recordings) > AUDIO_LIMIT:
            t = self.recordings[::-1]
            t.pop()
            self.recordings = t[::-1]
        while len(self.spectrograms) >AUDIO_LIMIT:
            t = self.spectrograms[::-1]
            t.pop()
            self.spectrograms = t[::-1]
        while len(self.filenames) > AUDIO_LIMIT:
            t = self.filenames[::-1]
            t.pop()
            self.filenames = t[::-1]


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
        
    def choose_file(self, name = None, index = 0):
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
            try:
                self.recordings[index] = frames
            except IndexError:
                self.recordings.append(frames)
            try:
                self.filenames[index] = self.opened_file
            except IndexError:
                self.filenames.append(self.opened_file)
        self.show_spectrogram(audio = self.opened_file, index = index)
        self._update()

    def stop_recording(self):
        if OVERWRITE is False:
            name = "recordings/({0})".format(gen_timestamp())+self.filename
        else:
            name = "recordings/"+self.filename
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
        self.choose_file(name = name, index = 1)
    def show_spectrogram(self, audio = RECORDING_FILE_NAME, new = False, index = 0):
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
        try:
            self.spectrograms[index] = x
        except IndexError:
            self.spectrograms.append(x)
        self._update()
        plt.show()
    def compare_streams(self, chunk=1024):
        #offset is given in ms but each spectogram bucket is of width RESOLUTION ms
        try:
            a, b = self.spectrograms
            if type(a) == str or type(b) == str:
                print("bullshit")
                pop_up("Not enough recordings stored to compare!", icon = "error")
                return None
        except ValueError as e:
            raise e
            pop_up("Not enough recordings stored to compare!", icon = "error")
            return None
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
        diff = a-b
        fig, ax = plt.subplots()
        img = librosa.display.specshow(diff.data, sr = "44100", hop_length = "1024")
        librosa.display.colorbar_db(img)
        plt.show()
        return diff
        
#TODO
#axis labels on the compare spectrogram
#error on line 311 is raised when closing the load file dialogue box without selecting a file


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Voice Matcher v0.67.9")
    root.resizable(0, 0)
    root.iconbitmap("icons/symbol.ico")
    LOWER_LIMIT = tk.IntVar(value = 0)
    UPPER_LIMIT = tk.IntVar(value = 5000)
    OFFSET = tk.IntVar(value = 0)
    PLAYBACK_SEL = tk.IntVar(value = 0)
    REFRESH_ICON = tk.PhotoImage(file = "icons/refresh.png")
    REFRESH_ICON = REFRESH_ICON.subsample(13)
    PLAY_ICON = tk.PhotoImage(file = "icons/play.png")
    PLAY_ICON = PLAY_ICON.subsample(13)
    STOP_ICON = tk.PhotoImage(file = "icons/stop.png")
    STOP_ICON = STOP_ICON.subsample(13)
    DELETE_ICON = tk.PhotoImage(file = "icons/bin.png")
    DELETE_ICON = DELETE_ICON.subsample(13)

    tk.Label(root, text  = "Instructions", font = "Verdana 9 underline").grid(row=0,column=0, padx = (5, 0), sticky = "w")

    instructions = tk.Label(master=root, text='''1. Set your spectrogram settings
2. Select an audio file using "Load Audio".
3. Record your own audio to compare.
4. Set the offset to align the two waveforms.
5. Press "Compare" to generate a third spectrogram
    of the differences between the two recordings.
    
-   Press "Open Settings" to adjust default settings
     and the refresh button to apply your changes.''', justify="left", anchor="w")
    instructions.grid(row=1, column=0, columnspan=10, sticky="w", padx = (5, 0))

    line = ttk.Separator(root, orient="horizontal")
    line.grid(row=2, column=0, columnspan=10, sticky="ew", pady=5)
    tk.Label(root, text  = "Spectrogram Settings", font = "Verdana 9 underline").grid(row = 3, column = 0, stick = "w", padx = (5,0))
    label_u = tk.Label(master=root, text="Upper Limit (Hz)")
    label_u.grid(row=4, column=0, sticky="w", padx = (5, 0))
    upper_display_limit = tk.Scale(from_=500, to=12000, orient="horizontal", variable=UPPER_LIMIT, length=200)
    upper_display_limit.grid(row=4, column=1, columnspan = 10, sticky="nw", padx =(0, 10))

    label_l = tk.Label(master=root, text="Lower Limit (Hz)")
    label_l.grid(row=5, column=0, sticky="w", padx = (5, 0))
    lower_display_limit = tk.Scale(from_=0, to=500, orient="horizontal", variable=LOWER_LIMIT, length=200)
    lower_display_limit.grid(row=5, column=1, columnspan = 10, sticky="w", padx =(0, 10))

    label_o = tk.Label(master=root, text="Offset (ms)")
    label_o.grid(row=6, column=0, sticky="w", padx = (5, 0))
    offset_limit = tk.Scale(from_=0, to=OFFSET_LIMIT, orient="horizontal", variable=OFFSET, length=200) #a bit buggy
    offset_limit.grid(row=6, column=1, columnspan = 10, sticky="nw", padx =(0, 10))

    tk.Button(master = root, text = "Close All Spectrograms", command = close_spectragrams).grid(row = 7, column = 0, sticky = "w", pady = 5, padx = (10, 0))

    line = ttk.Separator(root, orient="horizontal")
    line.grid(row=8, column=0, columnspan=10, sticky="ew", pady=5)
    tk.Label(root, text  = "Load Audio", font = "Verdana 9 underline").grid(row = 9, column = 0, stick = "w", padx = (5,0))

    recorder = AudioRecorder(root, filename = RECORDING_FILE_NAME)
    recorder.grid(row=10, column=0, columnspan=10, sticky="w")

    line = ttk.Separator(root, orient="horizontal")
    line.grid(row=11, column=0, columnspan=10, sticky="ew", pady=5)

    s_b = tk.Button(root, text = "Open Settings", command = open_settings, bg = COLOUR1, activebackground = COLOUR2)
    r_b = tk.Button(root, image = REFRESH_ICON, command = load_settings)
    s_b.grid(row =100, column = 0, pady=5)
    r_b.grid(row =100, column = 1, sticky = "w", pady=5)
    line = ttk.Separator(root, orient="horizontal")
    line.grid(row=101, column=0, columnspan=10, sticky="ew", pady=5)

    p_l = tk.Label(root, text  = "Play Audio", font = "Verdana 9 underline")
    p_l.grid(row = 12, column = 0, sticky = "w", pady = 5, padx = (5, 0))
    for i in range(AUDIO_LIMIT):
        try:
            p_l = tk.Label(root, text  = "{0}:".format(["Loaded Audio", "Recording"][i]))
        except IndexError:
            p_l = tk.Label(root, text  = f"Audio {i}")
        p_l.grid(row = 13+i, column = 0, sticky = "w", padx = (5, 0))
        playback_select = tk.Radiobutton(root, variable = PLAYBACK_SEL, value = i)
        playback_select.grid(row = 13+i, column = 1, padx = (0,183))
    p_b = tk.Button(root, image = PLAY_ICON, command = _play_wav)
    p_b.grid(row = 12, column = 1, sticky = "w")
    line = ttk.Separator(root, orient="horizontal")
    line.grid(row=15, column=0, columnspan=10, sticky="ew", pady=5)
    root.grid_columnconfigure(1, weight=1)
    root.mainloop()


