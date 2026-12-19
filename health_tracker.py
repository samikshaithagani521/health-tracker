from tkinter import *
import customtkinter as custom
import random
import os
from datetime import date
from PIL import Image,ImageTk
import matplotlib
matplotlib.use("Agg")   # graphs are drawn inside our own window, so pyplot must not open its own
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import csv

# Run from the script's own folder so the images and CSV files are always found
os.chdir(os.path.dirname(os.path.abspath(__file__)))

custom.set_appearance_mode("dark")
root = custom.CTk()
root.geometry("700x500")
root.title("Health Tracker")
root.resizable(False,False)
frame_index = 0
aft = None
cx = 0
cy = 1

def is_number(x):
    try:
        float(x)
        return True
    except (ValueError, TypeError):
        return False

def to_float(x, default=0.0):
    try:
        return float(x)
    except (ValueError, TypeError):
        return default

def read_rows(name):
    # All non-empty rows of a client's daily data file
    with open(f"{name}.csv", 'r', newline='') as f:
        return [row for row in csv.reader(f) if len(row) >= 6]

def read_week(name, week):
    # Rows of one week: week 1 = entries 1-7, week 2 = entries 8-14, ...
    d_week = {'week 1':0,'week 2':7,'week 3':14,'week 4':21}
    start = d_week[week]
    return read_rows(name)[start:start+7]

def existing_names():
    try:
        with open('profile.csv','r',newline='') as f:
            return [row[0] for row in csv.reader(f) if row]
    except FileNotFoundError:
        return []

def on_close():
    # Stop the logo animation and close graphs before closing the window
    if aft is not None:
        try:
            root.after_cancel(aft)
        except Exception:
            pass
    plt.close('all')
    # cancel every pending timer (CustomTkinter's too) so no "invalid command name" errors appear
    for job in root.tk.call('after', 'info'):
        try:
            root.after_cancel(job)
        except Exception:
            pass
    root.quit()
    root.destroy()

root.protocol("WM_DELETE_WINDOW", on_close)
class pg_frames():
    def __init__(self,master):
        self.pg_frame = custom.CTkFrame(master)
    def place(self):
        self.pg_frame.place(relx=0,rely=0,relwidth = 1,relheight=1)
    def destroy(self):
        self.pg_frame.destroy()

def p1_page():
    #CLIENT PAGE
    global cx,cy,p1
    p1 = pg_frames(root)
    p1.place()
    p1.pg_frame.configure(fg_color = "#022F58")
    p1_title = custom.CTkLabel(p1.pg_frame,text="CLIENTS",font=('Times New Roman',30),bg_color="#022F58")
    p1_title.place(relx = 0.5,rely = 0.05,anchor = 'center')
    p1_sub = custom.CTkFrame(p1.pg_frame,fg_color = "#3A506B")
    p1_sub.place(relx = 0.05,rely = 0.09,relheight=0.85,relwidth=0.9)

    def add_profile():
        add = custom.CTkToplevel(root,fg_color = "#3A506B")
        add.geometry("300x300")
        add.title('Profile')
        add.resizable(False,False)
        title = custom.CTkLabel(add,text = 'PROFILE',font = ('Times New Roman',30))
        title.place(relx = 0.5,rely = 0.05, anchor = 'center')
       
        name = custom.CTkLabel(add,text = "Name :",font = ('Arial',15))
        ename = custom.CTkEntry(add)
        age = custom.CTkLabel(add,text = "Age :",font = ('Arial',15))
        eage = custom.CTkEntry(add)
        gender = custom.CTkLabel(add,text = "Gender :",font = ('Arial',15))
        height = custom.CTkLabel(add,text = "Height :",font = ('Arial',15))
        eheight = custom.CTkEntry(add)
        weight = custom.CTkLabel(add,text = "Weight :",font = ('Arial',15))
        eweight = custom.CTkEntry(add)
       
        rad_var = custom.StringVar(value="")
        male = custom.CTkRadioButton(add,text = 'Male',value="male",variable=rad_var).place(relx = 0.25,rely = 0.37)
        female = custom.CTkRadioButton(add,text = 'Female',value='female',variable=rad_var).place(relx=0.48,rely=0.37)
        err = custom.CTkLabel(add,text = "",font = ('Arial',12),text_color = "red",height = 20)
        err.place(relx = 0.5,rely = 0.7,anchor = 'center')
        # Make sure the popup opens in front of the main window
        add.after(100,lambda: (add.lift(),add.focus_force()))

        def profile_save():
            global cx,cy
            pname = ename.get().strip()
            # Check the inputs before saving
            if pname == "" or any(ch in pname for ch in '\\/:*?"<>|'):
                err.configure(text = "Enter a valid name")
                return
            if pname in existing_names():
                err.configure(text = "This name already exists")
                return
            if not (is_number(eage.get()) and is_number(eheight.get()) and is_number(eweight.get())):
                err.configure(text = "Age, height, weight must be numbers")
                return
            if float(eheight.get()) <= 0 or float(eweight.get()) <= 0:
                err.configure(text = "Height and weight must be above 0")
                return
            if rad_var.get() not in ('male','female'):
                err.configure(text = "Select a gender")
                return
            pfp_ml = ['m1.png','m2.png','m3.png']
            pfp_fl = ['f1.png','f2.png','f3.png']
            pick_pfp = random.randint(0,2)
            if rad_var.get() == 'male':
                p_image = Image.open(f'male_pfp\\{pfp_ml[pick_pfp]}')
            else:
                p_image = Image.open(f'female_pfp\\{pfp_fl[pick_pfp]}')
            f = open('profile.csv','a',newline='')
            profile_l = [pname,eage.get().strip(),rad_var.get(),eheight.get().strip(),eweight.get().strip(),pick_pfp]
            w = csv.writer(f)
            w.writerow(profile_l)
            f.close()
            ctk_p_image = custom.CTkImage(light_image = p_image,dark_image = p_image,size = (100,100))
            if cx%3==0 and cx!=0:
                cx = 0
                cy += 3
                custom.CTkButton(p1_sub,text=pname,image = ctk_p_image,command = lambda:p2_page(profile_l[0])).place(relx=3*(cx/10)+0.06,rely=0.1*cy)
            else:
                custom.CTkButton(p1_sub,text=pname,image = ctk_p_image,command = lambda:p2_page(profile_l[0])).place(relx=3*(cx/10)+0.06,rely=0.1*cy)
            cx+=1
            add.destroy()
       
        save = custom.CTkButton(add,text = "SAVE",font = ('Arial',15),command = profile_save).place(relx = 0.5,rely = 0.8,anchor = 'center')
       
        name.place(relx = 0.02, rely = 0.17)
        ename.place(relx = 0.23,rely = 0.17)
        age.place(relx = 0.02,rely = 0.27)
        eage.place(relx = 0.23,rely = 0.27)
        gender.place(relx = 0.02,rely = 0.37)
        height.place(relx = 0.02,rely = 0.47)
        eheight.place(relx = 0.23,rely = 0.47)
        weight.place(relx = 0.02,rely = 0.57)
        eweight.place(relx = 0.23,rely = 0.57)
    plus_icon = custom.CTkButton(p1_sub,text = "+",font=("Helvetica",20),fg_color = "#3A506B",width=15,height=15,command=add_profile)
    
    try:
        with open('profile.csv','r') as f:
            cr = csv.reader(f)
            pfp_ml = ['m1.png','m2.png','m3.png']
            pfp_fl = ['f1.png','f2.png','f3.png']
            cx = 0
            cy = 1
            for i in cr:
                if len(i) < 6:   # skip empty or broken rows
                    continue
                pick_pfp = random.randint(0,2)
                if i[2] == 'male':
                    a = f'{pfp_ml[int(i[5])]}'
                    p_image = Image.open(f'male_pfp\\{pfp_ml[int(i[5])]}')
                else:
                    a = f'{pfp_fl[int(i[5])]}'
                    p_image = Image.open(f'female_pfp\\{pfp_fl[int(i[5])]}')
                ctk_p_image = custom.CTkImage(light_image = p_image,dark_image = p_image,size = (100,100))
                if cx%3 == 0 and cx!=0:
                    cx = 0
                    cy += 3
                    custom.CTkButton(p1_sub,text=i[0],image = ctk_p_image,command = lambda c = i:p2_page(c[0])).place(relx=3*(cx/10)+0.06,rely=0.1*cy)
                else:
                    custom.CTkButton(p1_sub,text=i[0],image = ctk_p_image,command = lambda c = i:p2_page(c[0])).place(relx=3*(cx/10)+0.06,rely=0.1*cy)  
                cx+=1
    except FileNotFoundError:
        pass
    plus_icon.place(relx = 0.93, rely = 0.07, anchor = 'w')
   
    back = custom.CTkButton(p1.pg_frame,text = '←',font=('Helvetica',15),height=10,width=13,command = lambda:page_switcher('p1')).place(relx=0.01,rely=0.96,anchor='w')
def p0_page():
    global p0,aft
    home_background = Image.open("home_background.jpg")
    ctk_image_home = custom.CTkImage(light_image=home_background,dark_image=home_background,size=(700,500))
   
    p0 = pg_frames(root)
    p0.place()
    bg_label = custom.CTkLabel(p0.pg_frame,text='',image = ctk_image_home)
    bg_label.pack(fill='both',expand=True)

    heading = custom.CTkLabel(p0.pg_frame,text = 'HEALTH TRACKER',font =('Times New Roman',30),bg_color="#022F58")
    heading.place(relx = 0.5, rely = 0.05,anchor="center")
    # LOGO
    logo = Image.open("heartbeat.gif")

    frames = []
    try:  #Capturing each frame of the gif
        while True:
            frame = custom.CTkImage(logo.copy().convert("RGBA"),size=(275,275)) #RGBA converts to color pallete
            frames.append(frame)
            logo.seek(len(frames))
    except EOFError:
        pass
   
    label = custom.CTkLabel(p0.pg_frame,text="",bg_color="#022F58") # Creating label to display the image
    label.place(relx=0.5,rely=0.38,anchor='center')
    aft = None
   
    def animate_logo():
        global aft,frame_index
        frame_index = (frame_index + 1)%len(frames) #Moves to next frame and repeats
        label.configure(image = frames[frame_index])
        aft = root.after(20,animate_logo)  #repeats exvery 20 milisecond
    animate_logo()

    #START
    start = custom.CTkButton(p0.pg_frame,text = "START",font=('Arial',20),width = 150,height = 50,command = lambda:page_switcher('start'))
    start.place(relx = 0.5,rely = 0.85,anchor = 'center')
# ----------------------------------------------------------------
# WEEK PAGE (p3_page)
# ----------------------------------------------------------------
def p3_page(name,week):
    global p3
    # coming back from Summary / Reports / Goals / BMI: remove those pages first
    destroy_pages('p3','ws','vg','bmi_page','goals_pg')
    p3 = pg_frames(root)
    p3.place()
    p3.pg_frame.configure(fg_color="#022F58")

    # Sidebar
    sidebar = custom.CTkFrame(p3.pg_frame, fg_color="#3A506B")
    sidebar.place(relx=0.02, rely=0.05, relheight=0.9, relwidth=0.2)

    custom.CTkLabel(sidebar, text="Menu", font=('Arial', 20)).pack(pady=10)
    custom.CTkButton(sidebar, text="View Summary",command = lambda : weekly_summary_page(name,week)).pack(pady=10)
    custom.CTkButton(sidebar, text="Reports",command = lambda : view_graphs_page(name,week)).pack(pady=10)
    custom.CTkButton(sidebar, text="Goals",command = lambda: goals_page(name,week)).pack(pady=10)
    custom.CTkButton(sidebar, text="BMI",command =  lambda:bmi_weight_page(name,week)).pack(pady=10)
    custom.CTkButton(sidebar, text="← Back", command=lambda: page_switcher('p3')).pack(pady=30)

    # Main area
    main_frame = custom.CTkFrame(p3.pg_frame, fg_color="#3A506B")
    main_frame.place(relx=0.25, rely=0.05, relheight=0.9, relwidth=0.7)

    custom.CTkLabel(main_frame, text=f"{name}'s {week} Data", font=('Times New Roman', 25)).place(relx=0.5, rely=0.05, anchor='center')

    # Load data from CSV
    data = []
    dates = []
    try:
        data = read_week(name, week)
        dates = [i[5] for i in data]
    except FileNotFoundError:
        data = []
        dates = []

    # Dropdown for dates
    selected_date = custom.StringVar(value=dates[0] if dates else "No Data")

    def show_data(selected):
        # Clear previous labels
        for widget in main_frame.winfo_children()[2:]:
            widget.destroy()
        for row in data:
            if row[5] == selected:
                labels = ["Sleep", "Water Intake", "Steps", "Calories", "Mood Level", "Date"]
                for i in range(6):
                    custom.CTkLabel(main_frame, text=f"{labels[i]}: {row[i]}", font=('Arial', 15)).place(relx=0.1, rely=0.2 + i * 0.1)

    date_menu = custom.CTkOptionMenu(main_frame, values=dates if dates else ["No entries"], variable=selected_date, command=show_data)
    date_menu.place(relx=0.5, rely=0.15, anchor='center')

    if dates:
        show_data(dates[0])
# ----------------------------------------------------------------
# WEEKLY SUMMARY PAGE
# ----------------------------------------------------------------
def weekly_summary_page(name,week):
    global ws
    ws = pg_frames(root)
    ws.place()
    ws.pg_frame.configure(fg_color="#022F58")

    # Sidebar
    sidebar = custom.CTkFrame(ws.pg_frame, fg_color="#3A506B")
    sidebar.place(relx=0.02, rely=0.05, relheight=0.9, relwidth=0.2)

    custom.CTkLabel(sidebar, text="Menu", font=('Arial', 20)).pack(pady=10)
    custom.CTkButton(sidebar, text="← Back", command=lambda: p3_page(name,week)).pack(pady=30)

    # Main summary frame
    main_frame = custom.CTkFrame(ws.pg_frame, fg_color="#3A506B")
    main_frame.place(relx=0.25, rely=0.05, relheight=0.9, relwidth=0.7)	

    custom.CTkLabel(main_frame, text="WEEKLY SUMMARY", font=('Times New Roman', 28)).place(relx=0.5, rely=0.05, anchor='center')

    # Try loading user data
    data = []
    try:
        data = read_week(name, week)

        if not data:
            custom.CTkLabel(main_frame, text="No data available yet!", font=('Arial', 18)).place(relx=0.5, rely=0.5, anchor='center')
            return

        # Get last 7 entries
        week_data = data[:]

        # Calculate averages
        avg_sleep = round(sum(to_float(i[0]) for i in week_data) / len(week_data), 2)
        avg_water = round(sum(to_float(i[1]) for i in week_data) / len(week_data), 2)
        avg_steps = round(sum(to_float(i[2]) for i in week_data) / len(week_data), 2)
        avg_cal = round(sum(to_float(i[3]) for i in week_data) / len(week_data), 2)
        avg_mood = round(sum(to_float(i[4]) for i in week_data) / len(week_data), 2)

        # Overview section
        overview_title = custom.CTkLabel(main_frame, text=f"Last 7 Days Overview ({len(week_data)} entries)", font=('Arial', 20))
        overview_title.place(relx=0.5, rely=0.13, anchor='center')

        summary_texts = [
            f"😴 Avg Sleep: {avg_sleep} hrs",
            f"🔥 Avg Calories: {avg_cal}",
            f"🚶‍♂️ Avg Steps: {avg_steps}",
            f"💧 Avg Water: {avg_water} L",
            f"😊 Avg Mood: {avg_mood}/10"
        ]
        for i, t in enumerate(summary_texts):
            custom.CTkLabel(main_frame, text=t, font=('Arial', 17)).place(relx=0.1, rely=0.2 + i * 0.07)

        # Behavioral Insights
        custom.CTkLabel(main_frame, text="Behavioral Insights", font=('Times New Roman', 22, 'bold')).place(relx=0.1, rely=0.57)
        y = 0.62
        if avg_sleep >= 7:
            custom.CTkLabel(main_frame, text="✅ Great sleep habits! You're getting the recommended 7–9 hours.",
                            font=('Arial', 15)).place(relx=0.1, rely=y)
            y += 0.05
        if avg_water >= 2:
            custom.CTkLabel(main_frame, text="✅ Excellent hydration! Keep it up!",
                            font=('Arial', 15)).place(relx=0.1, rely=y)
            y += 0.05
        if avg_steps >= 5000:
            custom.CTkLabel(main_frame, text="✅ Good consistency in steps — keep up the momentum.",
                            font=('Arial', 15)).place(relx=0.1, rely=y)
            y += 0.05
        if avg_mood >= 7:
            custom.CTkLabel(main_frame, text="😊 Your mood is positive! Keep doing what makes you happy.",
                            font=('Arial', 15)).place(relx=0.1, rely=y)

        # Breakdown section
        custom.CTkLabel(main_frame, text="Daily Breakdown", font=('Times New Roman', 22, 'bold')).place(relx=0.1, rely=0.83)
        breakdown_frame = custom.CTkScrollableFrame(main_frame, fg_color="#2C4A64")
        breakdown_frame.place(relx=0.08, rely=0.88, relwidth=0.92, relheight=0.1)

        for i in week_data:
            custom.CTkLabel(breakdown_frame,
                            text=f"📅 {i[5]} | Sleep: {i[0]} | Water: {i[1]} | Steps: {i[2]} | Calories: {i[3]} | Mood: {i[4]}",
                            font=('Arial', 13)).pack(anchor='w', pady=2)

    except FileNotFoundError:
        custom.CTkLabel(main_frame, text="⚠️ No records found for this user.", font=('Arial', 18)).place(relx=0.5, rely=0.5, anchor='center')   
def p2_page(name):
    global p2
    p2 = pg_frames(root)
    p2.place()
    p2.pg_frame.configure(fg_color = "#022F58")
    
    pfp_ml = ['m1.png','m2.png','m3.png']
    pfp_fl = ['f1.png','f2.png','f3.png']
    f = open('profile.csv','r',newline='')
    cr = csv.reader(f)
    for i in cr:
        if len(i) >= 6 and i[0] == name:
            # float() so decimal values like 165.5 work
            age,height,weight = to_float(i[1]),to_float(i[3]),to_float(i[4])
            pick_pfp = random.randint(0,2)
            if i[2] == 'male':
                a = f'{pfp_ml[int(i[5])]}'
                p_image = Image.open(f'male_pfp\\{pfp_ml[int(i[5])]}')
            else:
                a = f'{pfp_fl[int(i[5])]}'
                p_image = Image.open(f'female_pfp\\{pfp_fl[int(i[5])]}')
            
    f.close()
    ctk_image = custom.CTkImage(light_image = p_image,dark_image = p_image,size = (150,150))
    name_label = custom.CTkLabel(p2.pg_frame,text=name,bg_color = "#3A506B",font = (20,30),height = 70,width=120).place(relx = 0.04,rely=0.1)
    pfp_label = custom.CTkLabel(p2.pg_frame,image = ctk_image,text="",height = 120,width=120).place(relx = 0.77,rely = 0.04)
    entry_frame = custom.CTkFrame(p2.pg_frame,fg_color = "#3A506B")
    entry_frame.place(relx = 0.04,rely=0.37,relheight = 0.55,relwidth = 0.5)
   
    #Display BMI
    bmi = round(weight / ((height/100)**2),2) if height > 0 else 0
    disp_bmi = custom.CTkLabel(p2.pg_frame,text=f"BMI\n{bmi}",font = ('Arial',38)).place(relx = 0.5,rely = 0.17,anchor = 'center')
   
    display_frame = custom.CTkFrame(p2.pg_frame,fg_color = "#3A506B")
    display_frame.place(relx = 0.7,rely=0.37,relheight = 0.55,relwidth = 0.27)
   
    dat = custom.CTkLabel(p2.pg_frame,text = f"Date: {date.today()}",font = ('Arial',20)).place(relx = 0.04,rely=0.3)
   
    #Getting Info
    sleep = custom.CTkLabel(entry_frame,text = "Sleep :",font = ('Arial',16))
    esleep = custom.CTkEntry(entry_frame)
    wat = custom.CTkLabel(entry_frame,text = "Water Intake :",font = ('Arial',16))
    ewat = custom.CTkEntry(entry_frame)
    steps = custom.CTkLabel(entry_frame,text = "Steps :",font = ('Arial',16))
    esteps = custom.CTkEntry(entry_frame)
    cal = custom.CTkLabel(entry_frame,text = "Calories Consumed :",font = ('Arial',16))
    ecal = custom.CTkEntry(entry_frame)
    mood = custom.CTkLabel(entry_frame,text = "Mood level :",font = ('Arial',16))
    level = ['1','2','3','4','5','6','7','8','9','10']
    dropmood = custom.CTkOptionMenu(entry_frame,values = level)
    weight = custom.CTkLabel(entry_frame,text = "Weight :",font = ('Arial',16))
    eweight = custom.CTkEntry(entry_frame)
   
    sleep.place(relx=0.02,rely=0.03)
    esleep.place(relx = 0.5,rely = 0.03)
    wat.place(relx=0.02,rely=0.17)
    ewat.place(relx = 0.5,rely = 0.17)
    steps.place(relx=0.02,rely=0.31)
    esteps.place(relx = 0.5,rely = 0.31)
    cal.place(relx=0.02,rely=0.45)
    ecal.place(relx = 0.5,rely = 0.45)
    mood.place(relx=0.02,rely=0.59)
    dropmood.place(relx=0.5,rely = 0.59)
    weight.place(relx = 0.02,rely = 0.73)
    eweight.place(relx = 0.5,rely = 0.73)
   
    msg_label = custom.CTkLabel(p2.pg_frame,text = "",font = ('Arial',13),text_color = "red",height = 20)
    msg_label.place(relx = 0.29,rely = 0.96,anchor = 'center')

    def info_save():
        # Check every field is a number before saving
        values = [esleep.get().strip(),ewat.get().strip(),esteps.get().strip(),ecal.get().strip(),eweight.get().strip()]
        if not all(is_number(v) for v in values):
            msg_label.configure(text = "Enter numbers in all fields",text_color = "red")
            return
        msg_label.configure(text = "Saved!",text_color = "lime")
        f = open(f'{name}.csv','a',newline="")
        # weight is saved as the 7th column (index 6), used by BMI and Goals pages
        data = [values[0],values[1],values[2],values[3],dropmood.get(),date.today(),values[4]]
        cw = csv.writer(f)
        cw.writerow(data)
        f.close()
       
        f = open(f'{name}.csv','r',newline="")
        cr = csv.reader(f)
        count = 0
        for i in cr:
            count+=1
        f.close()
        if count/7>0:
            w1 = custom.CTkButton(display_frame,text = 'Week 1',command = lambda: p3_page(name,'week 1')).place(relx = 0.1,rely = 0.1)
        if count/7>1:
            w2 = custom.CTkButton(display_frame,text = 'Week 2',command = lambda: p3_page(name,'week 2')).place(relx = 0.1,rely = 0.23)
        if count/7>2:
            w3 = custom.CTkButton(display_frame,text = 'Week 3',command = lambda: p3_page(name,'week 3')).place(relx = 0.1,rely = 0.36)
        if count/7>3:
            w4 = custom.CTkButton(display_frame,text = 'Week 4',command = lambda: p3_page(name,'week 4')).place(relx = 0.1,rely = 0.49)
    save = custom.CTkButton(entry_frame,text = "SAVE",font = ('Arial',15),command = info_save).place(relx = 0.5,rely = 0.91,anchor = 'center')
   
    #Display Week
    try:
        f = open(f'{name}.csv','r',newline="")
        cr = csv.reader(f)
        count = 0
        for i in cr:
            count+=1
        f.close()
        if count/7>0:
            w1 = custom.CTkButton(display_frame,text = 'Week 1',command = lambda: p3_page(name,'week 1')).place(relx = 0.1,rely = 0.1)
        if count/7>1:
            w2 = custom.CTkButton(display_frame,text = 'Week 2',command = lambda: p3_page(name,'week 2')).place(relx = 0.1,rely = 0.23)
        if count/7>2:
            w3 = custom.CTkButton(display_frame,text = 'Week 3',command = lambda: p3_page(name,'week 3')).place(relx = 0.1,rely = 0.36)
        if count/7>3:
            w4 = custom.CTkButton(display_frame,text = 'Week 4',command = lambda: p3_page(name,'week 4')).place(relx = 0.1,rely = 0.49)
    except FileNotFoundError:
        pass
    
    back = custom.CTkButton(p2.pg_frame,text = '←',font=('Helvetica',15),height=10,width=13,command = lambda:page_switcher('p2')).place(relx=0.01,rely=0.96,anchor='w')
# ----------------------------------------------------------------
# VIEW GRAPHS PAGE
# ----------------------------------------------------------------
def view_graphs_page(name,week):
    global vg
    vg = pg_frames(root)
    vg.place()
    vg.pg_frame.configure(fg_color="#022F58")

    # Sidebar
    sidebar = custom.CTkFrame(vg.pg_frame, fg_color="#3A506B")
    sidebar.place(relx=0.02, rely=0.05, relheight=0.9, relwidth=0.2)

    custom.CTkLabel(sidebar, text="Menu", font=('Arial', 20)).pack(pady=10)
    custom.CTkButton(sidebar, text="← Back", command=lambda: p3_page(name,week)).pack(pady=30)

    # Main Graph Area
    main_frame = custom.CTkFrame(vg.pg_frame, fg_color="#3A506B")
    main_frame.place(relx=0.25, rely=0.05, relheight=0.9, relwidth=0.7)

    custom.CTkLabel(main_frame, text="WEEKLY METRICS OVERVIEW", font=('Times New Roman', 25, 'bold')).place(relx=0.5, rely=0.05, anchor='center')

    # Load the selected week's data
    try:
        week_data = read_week(name, week)

        if not week_data:
            custom.CTkLabel(main_frame, text="No data found to plot!", font=('Arial', 18)).place(relx=0.5, rely=0.5, anchor='center')
            return

        dates = [row[5] for row in week_data]
        sleep = [to_float(row[0]) for row in week_data]
        water = [to_float(row[1]) for row in week_data]
        steps = [to_float(row[2]) for row in week_data]
        cal = [to_float(row[3]) for row in week_data]
        mood = [to_float(row[4]) for row in week_data]

    except FileNotFoundError:
        custom.CTkLabel(main_frame, text="⚠️ No CSV file found for user.", font=('Arial', 18)).place(relx=0.5, rely=0.5, anchor='center')
        return

    # Button Bar for Graph Selection
    tab_frame = custom.CTkFrame(main_frame, fg_color="#2C4A64")
    tab_frame.place(relx=0.05, rely=0.12, relwidth=0.9, relheight=0.08)

    selected_graph = custom.StringVar(value="Sleep")

    # Chart display frame
    chart_frame = custom.CTkFrame(main_frame, fg_color="#2C4A64")
    chart_frame.place(relx=0.05, rely=0.22, relwidth=0.9, relheight=0.73)

    def plot_graph(category):
        for widget in chart_frame.winfo_children():
            widget.destroy()

        fig, ax = plt.subplots(figsize=(6, 3), dpi=100)
        fig.patch.set_facecolor('#2C4A64')
        ax.set_facecolor('#2C4A64')
        plt.xticks(rotation=45, fontsize=8, color='white')
        plt.yticks(color='white')

        if category == "Sleep":
            ax.bar(dates, sleep, color='#70a1ff')
            ax.axhline(7, linestyle='--', color='lime', label="Recommended 7–9 hrs")
            ax.set_ylabel("Hours", color='white')
            ax.set_title(f"Daily Sleep Hours ({week.title()})", color='white')
        elif category == "Calories":
            ax.bar(dates, cal, color='#ff7f50')
            ax.axhline(2000, linestyle='--', color='lime', label="Avg: 2000 cal")
            ax.set_ylabel("Calories", color='white')
            ax.set_title(f"Daily Calorie Intake ({week.title()})", color='white')
        elif category == "Steps":
            ax.bar(dates, steps, color='#2ed573')
            ax.axhline(10000, linestyle='--', color='lime', label="Goal: 10,000 steps")
            ax.set_ylabel("Steps", color='white')
            ax.set_title(f"Daily Steps ({week.title()})", color='white')
        elif category == "Water":
            ax.bar(dates, water, color='#1e90ff')
            ax.axhline(2, linestyle='--', color='lime', label="Recommended: 2–3 L")
            ax.set_ylabel("Liters", color='white')
            ax.set_title(f"Daily Water Intake ({week.title()})", color='white')
        elif category == "Mood":
            ax.plot(dates, mood, color='#ff69b4', marker='o', linewidth=2)
            ax.axhline(7, linestyle='--', color='lime', label="Good mood: 7+")
            ax.set_ylabel("Mood Rating (1–10)", color='white')
            ax.set_title(f"Mood Trend ({week.title()})", color='white')

        ax.legend(facecolor='#2C4A64', labelcolor='white')
        canvas = FigureCanvasTkAgg(fig, master=chart_frame)
        fig.tight_layout()
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
        plt.close(fig)   # free memory; the picture stays on screen

    # Buttons for graph types
    options = ["Sleep", "Calories", "Steps", "Water", "Mood"]
    relx_pos = 0.05
    for opt in options:
        custom.CTkButton(tab_frame, text=opt, width=60, command=lambda o=opt: plot_graph(o)).place(relx=relx_pos, rely=0.25)
        relx_pos += 0.18

    # Initially plot sleep
    plot_graph("Sleep")
    # ----------------------------------------------------------------
# ----------------------------------------------------------------
# BMI & WEIGHT TRACKING PAGE
# ----------------------------------------------------------------
def bmi_weight_page(name,week):
    global bmi_page
    bmi_page = pg_frames(root)
    bmi_page.place()
    bmi_page.pg_frame.configure(fg_color="#022F58")

    # Sidebar
    sidebar = custom.CTkFrame(bmi_page.pg_frame, fg_color="#3A506B")
    sidebar.place(relx=0.02, rely=0.05, relheight=0.9, relwidth=0.2)

    custom.CTkLabel(sidebar, text="Menu", font=('Arial', 20)).pack(pady=10)
    custom.CTkButton(sidebar, text="← Back", command=lambda: p3_page(name,week)).pack(pady=30)

    # Main area
    main_frame = custom.CTkFrame(bmi_page.pg_frame, fg_color="#3A506B")
    main_frame.place(relx=0.25, rely=0.05, relheight=0.9, relwidth=0.7)

    # Title
    custom.CTkLabel(main_frame, text="⚖️  BMI Calculator & Weight Tracking", 
                    font=('Times New Roman', 28, 'bold')).place(relx=0.5, rely=0.06, anchor='center')

    # ---------------- BMI CALCULATOR ----------------
    bmi_frame = custom.CTkFrame(main_frame, fg_color="#2C4A64", corner_radius=10)
    bmi_frame.place(relx=0.05, rely=0.15, relwidth=0.9, relheight=0.35)

    custom.CTkLabel(bmi_frame, text="📊 Calculate BMI", font=('Arial', 20, 'bold')).place(relx=0.05, rely=0.05)

    custom.CTkLabel(bmi_frame, text="Height (cm):", font=('Arial', 15)).place(relx=0.05, rely=0.25)
    height_entry = custom.CTkEntry(bmi_frame, width=120)
    height_entry.place(relx=0.25, rely=0.25)

    custom.CTkLabel(bmi_frame, text="Weight (kg):", font=('Arial', 15)).place(relx=0.05, rely=0.45)
    weight_entry = custom.CTkEntry(bmi_frame, width=120)
    weight_entry.place(relx=0.25, rely=0.45)

    result_label = custom.CTkLabel(bmi_frame, text="", font=('Arial', 16))
    result_label.place(relx=0.05, rely=0.7)

    def calc_bmi():
        try:
            h = float(height_entry.get())
            w = float(weight_entry.get())
            bmi = round(w / ((h / 100) ** 2), 2)
            if bmi < 18.5:
                cat = "Underweight"
            elif bmi < 25:
                cat = "Normal weight"
            elif bmi < 30:
                cat = "Overweight"
            else:
                cat = "Obese"
            result_label.configure(text=f"BMI: {bmi}  ({cat})")
        except:
            result_label.configure(text="Invalid input.")

    custom.CTkButton(bmi_frame, text="Calculate BMI", command=calc_bmi).place(relx=0.55, rely=0.65)

    # BMI Reference
    ref_frame = custom.CTkScrollableFrame(main_frame, fg_color="#2C4A64", corner_radius=10)
    ref_frame.place(relx=0.05, rely=0.52, relwidth=0.9, relheight=0.15)
    custom.CTkLabel(ref_frame, text="📈 BMI Reference", font=('Arial', 20, 'bold')).pack(padx = 2,pady = 1)

    refs = [
        "Underweight: BMI < 18.5",
        "Normal weight: BMI 18.5 - 24.9",
        "Overweight: BMI 25 - 29.9",
        "Obese: BMI ≥ 30"
    ]
    for i, r in enumerate(refs):
        custom.CTkLabel(ref_frame, text=f"• {r}", font=('Arial', 15)).pack(padx= 10,pady = 5+(i*0.17))

    # ---------------- WEIGHT TREND GRAPH ----------------
    graph_frame = custom.CTkFrame(main_frame, fg_color="#2C4A64", corner_radius=10)
    graph_frame.place(relx=0.05, rely=0.7, relwidth=0.9, relheight=0.25)
    custom.CTkLabel(graph_frame, text="📉 Weight Tracking Over Time", font=('Arial', 20, 'bold')).pack(pady=5)

    # Fetch weight data
    try:
        with open(f"{name}.csv", 'r') as f:
            cr = csv.reader(f)
            data = [row for row in cr if len(row) >= 7 and is_number(row[6])]
        dates = [row[5] for row in data[-7:]]
        weights = [float(row[6]) for row in data[-7:]]
    except:
        dates = []
        weights = []

    if not dates:
        custom.CTkLabel(graph_frame, text="No weight data available yet!", font=('Arial', 15)).pack(pady=30)
    else:
        fig, ax = plt.subplots(figsize=(5.5, 2.5), dpi=100)
        ax.plot(dates, weights, color='#ffcc00', marker='o', linewidth=2)
        ax.set_title("Weight Over Last 7 Entries", color='white')
        ax.set_xlabel("Date", color='white')
        ax.set_ylabel("Weight (kg)", color='white')
        ax.tick_params(colors='white')
        fig.patch.set_facecolor('#2C4A64')
        ax.set_facecolor('#2C4A64')
        plt.xticks(rotation=45, ha='right')

        canvas = FigureCanvasTkAgg(fig, master=graph_frame)
        fig.tight_layout()
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
        plt.close(fig)   # free memory; the picture stays on screen
        
# ----------------------------------------------------------------
# GOAL SETTING & PROGRESS PAGE
# ----------------------------------------------------------------
def goals_page(name,week):
    global goals_pg
    goals_pg = pg_frames(root)
    goals_pg.place()
    goals_pg.pg_frame.configure(fg_color="#022F58")

    # Sidebar
    sidebar = custom.CTkFrame(goals_pg.pg_frame, fg_color="#3A506B")
    sidebar.place(relx=0.02, rely=0.05, relheight=0.9, relwidth=0.2)
    custom.CTkLabel(sidebar, text="Menu", font=('Arial', 20)).pack(pady=10)
    custom.CTkButton(sidebar, text="← Back", command=lambda: p3_page(name,week)).pack(pady=30)

    # Main Area
    main_frame = custom.CTkFrame(goals_pg.pg_frame, fg_color="#3A506B")
    main_frame.place(relx=0.25, rely=0.05, relwidth=0.7, relheight=0.9)

    # Title
    custom.CTkLabel(main_frame, text="🎯 Goal Setting", font=('Times New Roman', 28, 'bold')).place(relx=0.5, rely=0.07, anchor='center')
    custom.CTkLabel(main_frame, text="Set your wellness goals and track your progress!",
                    font=('Arial', 15)).place(relx=0.5, rely=0.13, anchor='center')

    # Frame for inputs
    goal_frame = custom.CTkFrame(main_frame, fg_color="#2C4A64", corner_radius=10)
    goal_frame.place(relx=0.05, rely=0.2, relwidth=0.9, relheight=0.35)

    custom.CTkLabel(goal_frame, text="📋 Set Your Goals", font=('Arial', 20, 'bold')).place(relx=0.05, rely=0.05)

    # Input fields
    custom.CTkLabel(goal_frame, text="Sleep Goal (hours/day):", font=('Arial', 15)).place(relx=0.05, rely=0.22)
    sleep_goal = custom.CTkEntry(goal_frame, width=120)
    sleep_goal.place(relx=0.55, rely=0.22)

    custom.CTkLabel(goal_frame, text="Steps Goal (steps/day):", font=('Arial', 15)).place(relx=0.05, rely=0.38)
    steps_goal = custom.CTkEntry(goal_frame, width=120)
    steps_goal.place(relx=0.55, rely=0.38)

    custom.CTkLabel(goal_frame, text="Water Goal (liters/day):", font=('Arial', 15)).place(relx=0.05, rely=0.54)
    water_goal = custom.CTkEntry(goal_frame, width=120)
    water_goal.place(relx=0.55, rely=0.54)

    custom.CTkLabel(goal_frame, text="Weight Goal (kg):", font=('Arial', 15)).place(relx=0.05, rely=0.70)
    weight_goal = custom.CTkEntry(goal_frame, width=120)
    weight_goal.place(relx=0.55, rely=0.70)

    # Load existing goals if available
    goal_file = f"{name}_goals.csv"
    try:
        with open(goal_file, 'r') as f:
            goals = list(csv.reader(f))[0]
            sleep_goal.insert(0, goals[0])
            steps_goal.insert(0, goals[1])
            water_goal.insert(0, goals[2])
            weight_goal.insert(0, goals[3])
    except:
        pass

    # Save goals
    def save_goals():
        with open(goal_file, 'w', newline='') as f:
            csv.writer(f).writerow([
                sleep_goal.get(), steps_goal.get(), water_goal.get(), weight_goal.get()
            ])
        custom.CTkLabel(main_frame, text="✅ Goals Saved Successfully!",
                        font=('Arial', 14), text_color="lime").place(relx=0.5, rely=0.56, anchor='center')

    custom.CTkButton(goal_frame, text="💾 Save Goals", command=save_goals).place(relx=0.4, rely=0.86)

    # ----------------------------------------
    # GOAL PROGRESS SECTION
    # ----------------------------------------
    progress_frame = custom.CTkScrollableFrame(main_frame,fg_color = "#2C4A64")  # Assuming you have a root window
    progress_frame.place(relx=0.05, rely=0.6, relwidth=0.9, relheight=0.35)

    try:
        with open(goal_file, 'r') as f:
            goals = list(csv.reader(f))[0]
        sleep_g, steps_g, water_g, weight_g = map(float, goals)

        cr = read_rows(name)
        week_data = cr[-7:]

        if not week_data:
            custom.CTkLabel(progress_frame, text="No data yet!", font=('Arial', 15)).pack(pady=20)
        else:
            avg_sleep = sum(to_float(r[0]) for r in week_data) / len(week_data)
            avg_steps = sum(to_float(r[2]) for r in week_data) / len(week_data)
            avg_water = sum(to_float(r[1]) for r in week_data) / len(week_data)
            last_weight = to_float(week_data[-1][6]) if len(week_data[-1]) > 6 else 0

            sleep_progress = round((avg_sleep / sleep_g) * 100, 1)
            steps_progress = round((avg_steps / steps_g) * 100, 1)
            water_progress = round((avg_water / water_g) * 100, 1)
            weight_diff = round(last_weight - weight_g, 1)

            # Display current goals
            custom.CTkLabel(progress_frame, text=f"📈 Current Goals", font=('Arial', 18, 'bold')).pack(pady=5)
            custom.CTkLabel(progress_frame, text=f"😴 Sleep: {sleep_g} hrs/day", font=('Arial', 15)).pack(pady=5)
            custom.CTkLabel(progress_frame, text=f"🚶‍♂️ Steps: {int(steps_g)} steps/day", font=('Arial', 15)).pack(pady=5)
            custom.CTkLabel(progress_frame, text=f"💧 Water: {water_g} L/day", font=('Arial', 15)).pack(pady=5)
            custom.CTkLabel(progress_frame, text=f"⚖️ Weight: {weight_g} kg", font=('Arial', 15)).pack(pady=5)

            # Progress report
            custom.CTkLabel(progress_frame, text=f"🎯 Goal Progress (Last 7 Days)", font=('Arial', 18, 'bold')).pack(pady=5)
            custom.CTkLabel(progress_frame, text=f"Sleep: {sleep_progress}%", font=('Arial', 15)).pack(pady=5)
            custom.CTkLabel(progress_frame, text=f"Steps: {steps_progress}%", font=('Arial', 15)).pack(pady=5)
            custom.CTkLabel(progress_frame, text=f"Water: {water_progress}%", font=('Arial', 15)).pack(pady=5)
            custom.CTkLabel(progress_frame, text=f"Weight: {last_weight} kg", font=('Arial', 15)).pack(pady=5)

            if weight_diff > 0:
                custom.CTkLabel(progress_frame, text=f"⬇️ {weight_diff} kg above goal weight", text_color="red", font=('Arial', 14)).pack(pady=5)
            elif weight_diff < 0:
                custom.CTkLabel(progress_frame, text=f"⬆️ {abs(weight_diff)} kg below goal weight", text_color="lime", font=('Arial', 14)).pack(pady=5)
            else:
                custom.CTkLabel(progress_frame, text=f"🎉 Goal weight achieved!", text_color="gold", font=('Arial', 14)).pack(pady=5)
    except:
        custom.CTkLabel(progress_frame, text="⚠️ Please set your goals to view progress.", font=('Arial', 15)).pack(pady=20)
def destroy_pages(*names):
    # Remove old page frames so they don't pile up under the new page
    for n in names:
        pg = globals().get(n)
        if pg is not None:
            try:
                pg.destroy()
            except Exception:
                pass
            globals()[n] = None
    plt.close('all')

def page_switcher(p):
    global aft
    if p=='p1':
        destroy_pages('p1')
        p0_page()
    elif p == 'start':
        if aft is not None:
            root.after_cancel(aft)
            aft = None
        destroy_pages('p0')
        p1_page()
    elif p == 'p2':
        destroy_pages('p2')
    elif p=='p3':
        destroy_pages('p3','p2','p1')
        p1_page()
       

p0_page()
root.mainloop()