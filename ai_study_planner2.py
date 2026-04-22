import customtkinter as ctk
import json, os, random, datetime
from tkinter import messagebox

# ---------------- AI PLAN GENERATOR ----------------
def generate_plan(subjects, days, daily_hours):
    plan = []
    start = datetime.date.today()
    diff_weight = {"Easy": 1, "Medium": 1.2, "Hard": 1.5}

    for i in range(days):
        date = start + datetime.timedelta(days=i)
        random.shuffle(subjects)
        total_weight = sum(diff_weight[s['difficulty']] for s in subjects)
        for s in subjects:
            minutes = int(daily_hours*60 * (diff_weight[s['difficulty']] / total_weight))
            plan.append({
                "date": date.strftime("%Y-%m-%d"),
                "subject": s["name"],
                "minutes": minutes,
                "difficulty": s["difficulty"],
                "status": "Pending"
            })
    return plan

# ---------------- DATA ----------------
def load_user_data(username):
    if os.path.exists("study_data.json"):
        with open("study_data.json","r") as f:
            data=json.load(f)
        return data.get(username, {"plans": {}, "current_plan": None})
    return {"plans": {}, "current_plan": None}

def save_user_data(username, user_data):
    all_data={}
    if os.path.exists("study_data.json"):
        with open("study_data.json","r") as f:
            all_data=json.load(f)
    all_data[username]=user_data
    with open("study_data.json","w") as f:
        json.dump(all_data,f,indent=4)

# ---------------- MAIN APP ----------------
class StudyPlannerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("AI Study Planner Pro+")
        self.geometry("950x650")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("green")

        self.username=None
        self.user_data={}
        self.subjects=[]
        self.current_plan_name=None
        self.daily_hours=4
        self.days=7
        self.create_login()

    def clear(self): [w.destroy() for w in self.winfo_children()]

    # ---------------- LOGIN ----------------
    def create_login(self):
        self.clear()
        f=ctk.CTkFrame(self); f.pack(expand=True)
        ctk.CTkLabel(f,text="AI Study Planner",font=("Arial",28,"bold")).pack(pady=20)
        self.name_entry=ctk.CTkEntry(f,placeholder_text="Enter your name",width=240)
        self.name_entry.pack(pady=10)
        ctk.CTkButton(f,text="Continue",command=self.login_user).pack(pady=10)

    def login_user(self):
        name=self.name_entry.get().strip()
        if not name:
            messagebox.showerror("Error","Please enter your name!")
            return
        self.username=name
        self.user_data=load_user_data(name)
        self.menu_screen()

    # ---------------- MAIN MENU ----------------
    def menu_screen(self):
        self.clear()
        f=ctk.CTkFrame(self); f.pack(expand=True)
        ctk.CTkLabel(f,text=f"Welcome, {self.username}",font=("Arial",26,"bold")).pack(pady=15)

        if self.user_data["plans"]:
            ctk.CTkLabel(f,text="Select a Plan:",font=("Arial",18)).pack(pady=5)
            for name in self.user_data["plans"].keys():
                btn_frame=ctk.CTkFrame(f); btn_frame.pack(pady=3)
                ctk.CTkButton(btn_frame,text=name,width=200,command=lambda p=name:self.open_plan(p)).pack(side="left",padx=5)
                ctk.CTkButton(btn_frame,text="🗑",width=40,fg_color="#e74c3c",
                               command=lambda p=name:self.delete_plan(p)).pack(side="left",padx=2)

        ctk.CTkButton(f,text="➕ Create New Plan",width=220,command=self.create_plan).pack(pady=15)
        ctk.CTkButton(f,text="🔁 Switch User",width=220,command=self.create_login).pack(pady=5)

    def open_plan(self,name):
        self.current_plan_name=name
        self.data=self.user_data["plans"][name]
        self.show_plan()

    # ---------------- CREATE / EDIT PLAN ----------------
    def create_plan(self,edit=False):
        self.clear()
        f=ctk.CTkFrame(self); f.pack(expand=True,fill="both",padx=40,pady=40)
        title="Edit Plan" if edit else "Create a New Study Plan"
        ctk.CTkLabel(f,text=title,font=("Arial",24,"bold")).pack(pady=10)

        if not edit: self.subjects=[]

        self.plan_name_entry=ctk.CTkEntry(f,placeholder_text="Plan Name",width=220)
        self.plan_name_entry.pack(pady=5)

        entry_frame=ctk.CTkFrame(f); entry_frame.pack(pady=5)
        self.subj_entry=ctk.CTkEntry(entry_frame,placeholder_text="Add Subject",width=150); self.subj_entry.pack(side="left",padx=5)
        self.diff_var=ctk.StringVar(value="Medium")
        ctk.CTkOptionMenu(entry_frame,variable=self.diff_var,values=["Easy","Medium","Hard"]).pack(side="left",padx=5)
        ctk.CTkButton(entry_frame,text="Add",command=self.add_subject).pack(side="left",padx=5)

        self.subj_label=ctk.CTkLabel(f,text="Subjects: None",font=("Arial",14)); self.subj_label.pack(pady=5)
        self.subj_remove_var=ctk.StringVar(value="Select subject")
        self.subj_dropdown=ctk.CTkOptionMenu(f,variable=self.subj_remove_var,values=[]); self.subj_dropdown.pack(pady=5)
        ctk.CTkButton(f,text="Remove Subject",command=self.remove_subject).pack(pady=5)

        # Sliders
        ctk.CTkLabel(f,text="Daily Hours:").pack(pady=2)
        self.hours_slider=ctk.CTkSlider(f,from_=1,to=10,command=self.update_hours); self.hours_slider.set(self.daily_hours); self.hours_slider.pack()
        self.hours_label=ctk.CTkLabel(f,text=f"{self.daily_hours} hours"); self.hours_label.pack(pady=2)

        ctk.CTkLabel(f,text="Total Days:").pack(pady=2)
        self.days_slider=ctk.CTkSlider(f,from_=1,to=14,command=self.update_days); self.days_slider.set(self.days); self.days_slider.pack()
        self.days_label=ctk.CTkLabel(f,text=f"{self.days} days"); self.days_label.pack(pady=2)

        action=self.update_plan if edit else self.save_new_plan
        ctk.CTkButton(f,text="Save Plan",command=action).pack(pady=10)
        ctk.CTkButton(f,text="⬅ Back",command=self.menu_screen).pack(pady=5)

        if edit:
            self.plan_name_entry.insert(0,self.current_plan_name)
            old=self.user_data["plans"][self.current_plan_name]["plan"]
            subjects_set=sorted(list({(t["subject"],t["difficulty"]) for t in old}))
            self.subjects=[{"name":s,"difficulty":d} for s,d in subjects_set]
            self.update_subject_display()

    # ---------------- ADD / REMOVE SUBJECT ----------------
    def add_subject(self):
        name=self.subj_entry.get().strip()
        diff=self.diff_var.get()
        if name:
            if any(s["name"]==name for s in self.subjects):
                messagebox.showwarning("Warning",f"'{name}' already added!")
            else:
                self.subjects.append({"name":name,"difficulty":diff})
                self.update_subject_display()
            self.subj_entry.delete(0,"end")

    def remove_subject(self):
        name=self.subj_remove_var.get()
        self.subjects=[s for s in self.subjects if s["name"]!=name]
        self.update_subject_display()

    def update_subject_display(self):
        self.subj_label.configure(text="Subjects: "+(", ".join(f"{s['name']}({s['difficulty']})" for s in self.subjects) if self.subjects else "None"))
        self.subj_dropdown.configure(values=[s["name"] for s in self.subjects])

    def update_hours(self,v):
        self.daily_hours=int(float(v))
        self.hours_label.configure(text=f"{self.daily_hours} hours")

    def update_days(self,v):
        self.days=int(float(v))
        self.days_label.configure(text=f"{self.days} days")

    # ---------------- SAVE / UPDATE PLAN ----------------
    def save_new_plan(self):
        name=self.plan_name_entry.get().strip()
        if not name or not self.subjects: messagebox.showerror("Error","Enter name and subjects!"); return
        plan=generate_plan(self.subjects,self.days,self.daily_hours)
        self.user_data["plans"][name]={"plan":plan}
        self.user_data["current_plan"]=name
        save_user_data(self.username,self.user_data)
        self.current_plan_name=name
        self.data=self.user_data["plans"][name]
        self.show_plan()

    def update_plan(self):
        old_plan=self.user_data["plans"][self.current_plan_name]["plan"]
        old_done={(t["date"],t["subject"]) for t in old_plan if t["status"]=="Done"}
        new_plan=generate_plan(self.subjects,self.days,self.daily_hours)
        for t in new_plan:
            if (t["date"],t["subject"]) in old_done: t["status"]="Done"
        self.user_data["plans"][self.current_plan_name]={"plan":new_plan}
        save_user_data(self.username,self.user_data)
        self.data=self.user_data["plans"][self.current_plan_name]
        self.show_plan()

    # ---------------- DELETE PLAN ----------------
    def delete_plan(self,name):
        if messagebox.askyesno("Delete Plan",f"Delete '{name}'?"):
            del self.user_data["plans"][name]
            if self.user_data["current_plan"]==name: self.user_data["current_plan"]=None
            save_user_data(self.username,self.user_data)
            self.menu_screen()

    # ---------------- SHOW PLAN ----------------
    def show_plan(self):
        self.clear()
        f=ctk.CTkFrame(self); f.pack(expand=True,fill="both",padx=30,pady=20)
        ctk.CTkLabel(f,text=f"{self.username}'s Plan: {self.current_plan_name}",font=("Arial",22,"bold")).pack(pady=10)
        p=self.progress()
        bar=ctk.CTkProgressBar(f,width=500); bar.set(p); bar.pack(pady=5)
        ctk.CTkLabel(f,text=f"Progress: {int(p*100)}%",font=("Arial",16)).pack(pady=5)

        scroll=ctk.CTkScrollableFrame(f,width=850,height=400); scroll.pack(pady=10)
        header=ctk.CTkLabel(scroll,text=f"{'Date':<12}{'Subject':<20}{'Time':<12}{'Difficulty':<12}{'Status':<8}",font=("Courier New",14,"bold"))
        header.pack(anchor="w",pady=3)

        for i,t in enumerate(self.data["plan"]):
            row=ctk.CTkFrame(scroll,fg_color="#1b1b1b"); row.pack(anchor="w",pady=2,fill="x")
            h,m=divmod(t["minutes"],60)
            status="✅" if t["status"]=="Done" else "❌"
            color="#00b894" if t["status"]=="Done" else "#e74c3c"
            text=f"{t['date']:<12}{t['subject']:<20}{h}h {m}m   {t['difficulty']:<12}{status:<8}"
            ctk.CTkLabel(row,text=text,font=("Courier New",13)).pack(side="left",padx=5)
            ctk.CTkButton(row,text=status,width=40,fg_color=color,command=lambda x=i:self.toggle_done(x)).pack(side="right",padx=10)

        tip=random.choice([
            "Keep going! Consistency is key.",
            "You're improving every day.",
            "Small progress is still progress!"])
        ctk.CTkLabel(f,text=tip,font=("Arial",14,"italic")).pack(pady=10)

        ctk.CTkButton(f,text="✏️ Edit Plan",command=lambda:self.create_plan(edit=True)).pack(pady=5)
        ctk.CTkButton(f,text="⬅ Back",command=self.menu_screen).pack(pady=5)

    # ---------------- TOGGLE DONE ----------------
    def toggle_done(self,i):
        t=self.data["plan"][i]; t["status"]="Done" if t["status"]=="Pending" else "Pending"
        save_user_data(self.username,self.user_data); self.show_plan()

    # ---------------- PROGRESS ----------------
    def progress(self):
        p=self.data.get("plan",[])
        if not p: return 0
        return sum(1 for t in p if t["status"]=="Done")/len(p)

if __name__=="__main__":
    app=StudyPlannerApp()
    app.mainloop()
