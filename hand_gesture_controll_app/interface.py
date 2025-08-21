import cv2
import tkinter as tk
from ttkbootstrap import Style
from tkinter import ttk
from PIL import Image, ImageTk
from gesture_module import GestureController
import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import StringVar


class GestureApp:
    def __init__(self, root):
        self.selected_hand = "right"  # Default hand
        self.hand_var = StringVar(value="right")
        self.root = root
        self.root.title("Hand Gesture App")
        self.root.geometry("1024x768")

        self.style = Style("darkly")
        self.gesture_controller = GestureController()
        
        self.head_menu()
        self.options_menu()
        self.displayed_menu()

        self.cap = cv2.VideoCapture(0)
        self.running = True
        self.update_video()

        self.volume_mode = StringVar(value="index")  # default mode is "index"
        self.selected = False
        self.mute_unmute_mode = StringVar(value="palm")  # default mode is "palm"
        self.next_prev_mode = StringVar(value="index_middle")  # default mode is "index_middle"
        self.play_pause_mode = StringVar(value="palm")  # default mode is "palm"

    def head_menu(self):
        tb.Label(self.root, text="Hand Gesture Control", font=("Helvetica", 24)).pack(anchor=NW, padx=10)

        frame_top = tb.Frame(self.root)
        frame_top.pack(fill=X, padx=10, pady=5)

        self.hand_var = StringVar(value="right")
        hand_chooser = ttk.Combobox(frame_top, values=['right', 'left'], textvariable=self.hand_var, state="readonly")
        hand_chooser.bind("<<ComboboxSelected>>", self.update_selected_hand)
        hand_chooser.pack(side=RIGHT, padx=5)

        tb.Label(frame_top, text="Select Hand:").pack(side=RIGHT)

    def update_selected_hand(self, event=None):
        self.selected_hand = self.hand_var.get()
        # self.gesture_controller.set_selected_hand(selected)

    def options_menu(self):
        frame_buttons = tb.LabelFrame(self.root, text="Options", padding=10)
        frame_buttons.pack(side=RIGHT, fill=Y, padx=10, pady=5)

        tb.Button(frame_buttons, text="Volume Control", command=lambda: self.show_settings_menu("Volume Control")).pack(fill=X, pady=10)
        tb.Button(frame_buttons, text="Play/Pause Control", bootstyle="success", command=lambda: self.show_play_pause_menu("Play/Pause Control")).pack(fill=X, pady=10)
        tb.Button(frame_buttons, text="Mute/Unmute Control", bootstyle="warning", command=lambda: self.show_mute_unmute_menu("Mute/Unmute Control")).pack(fill=X, pady=10)
        tb.Button(frame_buttons, text="Next/Prev Track", bootstyle="danger", command=lambda: self.show_next_prev_menu("Next/Prev Track")).pack(fill=X, pady=10)


    def displayed_menu(self):
        """Create the displayed menu with entry widgets."""
        inline_frame = tb.Frame(self.root)
        inline_frame.pack(pady=20)

        self.hand_status = StringVar(value="Hand: None")
        self.action_status = StringVar(value="Action: None")

        self.entry1 = tb.Entry(inline_frame, width=25, textvariable=self.hand_status, state='readonly')
        self.entry1.pack(side="left", padx=5)

        self.entry2 = tb.Entry(inline_frame, width=25, textvariable=self.action_status, state='readonly')
        self.entry2.pack(side="right", padx=5)

        self.content_frame = ttk.Frame(self.root)
        self.content_frame.pack(side=tk.LEFT, expand=TRUE, fill=tk.BOTH, padx=5, pady=10)

        self.video_frame = ttk.Frame(self.content_frame)
        self.video_frame.pack(expand=TRUE, fill=tk.BOTH)

        self.video_label = ttk.Label(self.video_frame)
        self.video_label.pack(expand=TRUE, fill=tk.BOTH)
        self.video_label.config(anchor=tk.CENTER)

        self.settings_frame = ttk.Frame(self.content_frame)
        self.settings_frame.pack_forget() 


    def set_status(self, hand=None, action=None, other=None):
        if hand:
            self.hand_status.set(f"Hand: {hand}")
        if action:
            self.action_status.set(f"Action: {action}")
        if other:
            self.other_status.set(other)

    def show_settings_menu(self, gesture_type):
        self.video_frame.pack_forget()
        self.settings_frame.pack(expand=TRUE, fill=tk.BOTH)

        for widget in self.settings_frame.winfo_children():
            widget.destroy()

        tb.Label(self.settings_frame, text=f"{gesture_type} Settings", font=("Helvetica", 18)).pack(pady=12)

        option_frame = tb.Frame(self.settings_frame)
        option_frame.pack(pady=20, fill=tk.X)

        left_frame = tb.Frame(option_frame)
        left_frame.pack(side=LEFT, expand=True, padx=10, fill=tk.BOTH)

        self.option_btn1 = tb.Button(left_frame, text="Circular Motion", width=25,
                                    command=lambda: self.set_volume_mode("index"))
        self.option_btn1.pack(pady=(0, 5))

        tb.Label(left_frame,
                text="  Rotate the index finger in a circular motion:\n-clockwise to increase volume,\n-counter-clockwise to decrease volume.",
                wraplength=250, font=("Helvetica", 12), justify="left").pack()

        right_frame = tb.Frame(option_frame)
        right_frame.pack(side=LEFT, expand=True, padx=10, fill=tk.BOTH)

        self.option_btn2 = tb.Button(right_frame, text="Thumbs Up / Thumbs Down", width=25,
                                    command=lambda: self.set_volume_mode("thumb"))
        self.option_btn2.pack(pady=(0, 5))

        tb.Label(right_frame,
                text="  Point the thumb toward the camera:\n-upward to increase volume,\n-downward to decrease volume.",
                wraplength=250, font=("Helvetica", 12), justify="left").pack()

        self.update_volume_buttons()

        tb.Button(
            self.settings_frame,
            text="Back to Camera",
            command=self.return_to_video,
            bootstyle="success"
    ).pack(pady=20)

    def set_volume_mode(self, mode):
        
        self.volume_mode.set(mode)
        self.gesture_controller.volume_mode = mode  
        self.update_volume_buttons()

    def update_volume_buttons(self):
        if self.volume_mode.get() == "index":
            self.selected = True
            self.volume_mode.set("index")  
            self.option_btn1.config(bootstyle="primary")
            self.option_btn2.config(bootstyle="secondary-outline")
        else:
            self.selected = True
            self.volume_mode.set("thumb")
            self.option_btn1.config(bootstyle="secondary-outline")
            self.option_btn2.config(bootstyle="primary")


    def show_play_pause_menu(self, gesture_type):
        self.video_frame.pack_forget()
        self.settings_frame.pack(expand=TRUE, fill=tk.BOTH)

        for widget in self.settings_frame.winfo_children():
            widget.destroy()

        tb.Label(self.settings_frame, text=f"{gesture_type} Settings", font=("Helvetica", 18)).pack(pady=12)

        option_frame = tb.Frame(self.settings_frame)
        option_frame.pack(pady=20, fill=tk.X)

        left_frame = tb.Frame(option_frame)
        left_frame.pack(side=LEFT, expand=True, padx=10, fill=tk.BOTH)

        self.option_btn1 = tb.Button(left_frame, text="Palm Hold", width=25,
                                    command=lambda: self.set_play_pause_mode("palm"))
        self.option_btn1.pack(pady=(0, 5))

        tb.Label(left_frame,
                text="  Show your palm to the camera and hold it still for at least 1 second.\n"
                    "   This will toggle play/pause for the video or music.",
                wraplength=250, font=("Helvetica", 12), justify="left").pack()

        right_frame = tb.Frame(option_frame)
        right_frame.pack(side=LEFT, expand=True, padx=10, fill=tk.BOTH)

        self.option_btn2 = tb.Button(right_frame, text="Index & Pinky", width=25,
                                    command=lambda: self.set_play_pause_mode("index_pinky"))
        self.option_btn2.pack(pady=(0, 5))

        tb.Label(right_frame,
                text="  Raise your index and pinky fingers to toggle play/pause for the video or music.",
                wraplength=250, font=("Helvetica", 12), justify="left").pack()

        self.update_play_pause_buttons()

        tb.Button(
            self.settings_frame,
            text="Back to Camera",
            command=self.return_to_video,
            bootstyle="success"
        ).pack(pady=20)


    def set_play_pause_mode(self, mode):
        
        self.play_pause_mode.set(mode)
        self.gesture_controller.play_pause_mode = mode  
        self.update_play_pause_buttons()

    def update_play_pause_buttons(self):
        if self.play_pause_mode.get() == "palm":
            self.selected = True
            self.play_pause_mode.set("palm")  
            self.option_btn1.config(bootstyle="primary")
            self.option_btn2.config(bootstyle="secondary-outline")
        else:
            self.selected = True
            self.play_pause_mode.set("index_pinky")
            self.option_btn1.config(bootstyle="secondary-outline")
            self.option_btn2.config(bootstyle="primary")

    def show_mute_unmute_menu(self, gesture_type):
        self.video_frame.pack_forget()
        self.settings_frame.pack(expand=TRUE, fill=tk.BOTH)

        for widget in self.settings_frame.winfo_children():
            widget.destroy()

        tb.Label(self.settings_frame, text=f"{gesture_type} Settings", font=("Helvetica", 18)).pack(pady=12)

        option_frame = tb.Frame(self.settings_frame)
        option_frame.pack(pady=20, fill=tk.X)

        left_frame = tb.Frame(option_frame)
        left_frame.pack(side=LEFT, expand=True, padx=10, fill=tk.BOTH)

        self.option_btn1 = tb.Button(left_frame, text="Palm Raise & Fist Hold", width=25,
                                    command=lambda: self.set_mute_unmute_mode("palm"))
        self.option_btn1.pack(pady=(0, 5))

        tb.Label(left_frame,
                text="  Show your palm to the camera, then make a fist and hold for 1 second to mute.\n Repeat the gesture to unmute.",
                wraplength=250, font=("Helvetica", 12) ,justify="left").pack()

        right_frame = tb.Frame(option_frame)
        right_frame.pack(side=LEFT, expand=True, padx=10, fill=tk.BOTH)

        self.option_btn2 = tb.Button(right_frame, text="Two-finger Point", width=25,
                                    command=lambda: self.set_mute_unmute_mode("fingers"))
        self.option_btn2.pack(pady=(0, 5))

        tb.Label(right_frame,
                text="  Point your index and middle fingers toward the screen to toggle mute/unmute.",
                wraplength=250, font=("Helvetica", 12), justify="left").pack()

        self.update_mute_unmute_buttons()

        tb.Button(
            self.settings_frame,
            text="Back to Camera",
            command=self.return_to_video,
            bootstyle="success"
        ).pack(pady=20)

    def set_mute_unmute_mode(self, mode):
        
        self.mute_unmute_mode.set(mode)
        self.gesture_controller.mute_unmute_mode = mode  
        self.update_mute_unmute_buttons()

    def update_mute_unmute_buttons(self):
        if self.mute_unmute_mode.get() == "palm":
            self.selected = True
            self.mute_unmute_mode.set("palm")  
            self.option_btn1.config(bootstyle="primary")
            self.option_btn2.config(bootstyle="secondary-outline")
        else:
            self.selected = True
            self.mute_unmute_mode.set("fingers")
            self.option_btn1.config(bootstyle="secondary-outline")
            self.option_btn2.config(bootstyle="primary")

    
    def show_next_prev_menu(self, gesture_type):
        self.video_frame.pack_forget()
        self.settings_frame.pack(expand=TRUE, fill=tk.BOTH)

        for widget in self.settings_frame.winfo_children():
            widget.destroy()

        tb.Label(self.settings_frame, text=f"{gesture_type} Settings", font=("Helvetica", 18)).pack(pady=12)

        option_frame = tb.Frame(self.settings_frame)
        option_frame.pack(pady=20, fill=tk.X)

        left_frame = tb.Frame(option_frame)
        left_frame.pack(side=LEFT, expand=True, padx=10, fill=tk.BOTH)

        self.option_btn1 = tb.Button(left_frame, text="Index and Middle Finger Swipe", width=25,
                                    command=lambda: self.set_next_prev_mode("index_middle"))
        self.option_btn1.pack(pady=(0, 5))

        tb.Label(left_frame,
                text="  Raise your index and middle fingers and swipe right for the next track, or swipe left for the previous one.",
                wraplength=250, font=("Helvetica", 12), justify="left").pack()

        # Right option: Thumb and Pinky
        right_frame = tb.Frame(option_frame)
        right_frame.pack(side=LEFT, expand=True, padx=10, fill=tk.BOTH)

        self.option_btn2 = tb.Button(right_frame, text="Thumb and Pinky", width=25,
                                    command=lambda: self.set_next_prev_mode("thumb_pinky"))
        self.option_btn2.pack(pady=(0, 5))

        tb.Label(right_frame,
                text="  Point your pinky to the right to go to the next track, or point your thumb to the left for the previous one.",
                wraplength=250, font=("Helvetica", 12), justify="left").pack()

        self.update_next_prev_buttons()

        tb.Button(
            self.settings_frame,
            text="Back to Camera",
            command=self.return_to_video,
            bootstyle="success"
        ).pack(pady=20)


    def set_next_prev_mode(self, mode):
        
        self.next_prev_mode.set(mode)
        self.gesture_controller.next_prev_mode = mode  
        self.update_next_prev_buttons()

    def update_next_prev_buttons(self):
        if self.next_prev_mode.get() == "index_middle":
            self.selected = True
            self.next_prev_mode.set("index_middle")  
            self.option_btn1.config(bootstyle="primary")
            self.option_btn2.config(bootstyle="secondary-outline")
        else:
            self.selected = True
            self.next_prev_mode.set("thumb_pinky")
            self.option_btn1.config(bootstyle="secondary-outline")
            self.option_btn2.config(bootstyle="primary")

    def return_to_video(self):
        self.settings_frame.pack_forget()
        self.video_frame.pack(expand=TRUE, fill=tk.BOTH)

    def update_video(self):        
        if self.running:
            ret, frame = self.cap.read()
            if ret:
                label_width = self.video_label.winfo_width()
                label_height = self.video_label.winfo_height()

                frame, action, hand = self.gesture_controller.process_frame(frame, selected_hand=self.selected_hand)
                self.set_status(hand=hand, action=action)

                if label_width > 0 and label_height > 0:
                    frame = cv2.resize(frame, (label_width, label_height))

                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(frame)
                imgtk = ImageTk.PhotoImage(image=img)
                self.video_label.imgtk = imgtk
                self.video_label.configure(image=imgtk)

        self.root.after(10, self.update_video)



    def on_close(self):
        self.running = False
        self.cap.release()
        self.root.destroy()


if __name__ == '__main__':
    root = tk.Tk()
    app = GestureApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)
    root.mainloop()
