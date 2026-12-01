import os, sqlite3, tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
APP = "AutoEarn Desktop"
folder = os.path.join(os.getenv("APPDATA", os.path.expanduser("~")), "AutoEarn")
os.makedirs(folder, exist_ok=True)
db = sqlite3.connect(os.path.join(folder, "autoearn.db"))
db.execute("""CREATE TABLE IF NOT EXISTS leads(id INTEGER PRIMARY KEY, added TEXT, business TEXT, contact TEXT, service TEXT, status TEXT, followup TEXT)""")
db.execute("""CREATE TABLE IF NOT EXISTS income(id INTEGER PRIMARY KEY, added TEXT, client TEXT, details TEXT, amount REAL, currency TEXT, paid INTEGER)""")
db.commit()
root=tk.Tk(); root.title(APP); root.geometry("1050x680"); root.minsize(850,560); root.configure(bg="#f3f5f9")
s=ttk.Style(); s.theme_use("clam"); s.configure("TNotebook.Tab",padding=(16,9),font=("Segoe UI",10,"bold")); s.configure("Treeview",rowheight=28)
head=tk.Frame(root,bg="#15243b"); head.pack(fill="x")
tk.Label(head,text="AutoEarn",font=("Segoe UI",24,"bold"),fg="white",bg="#15243b").pack(anchor="w",padx=22,pady=(12,0))
tk.Label(head,text="AI-assisted freelance business workspace",fg="#c7d5e8",bg="#15243b").pack(anchor="w",padx=24,pady=(0,12))
tabs=ttk.Notebook(root); tabs.pack(fill="both",expand=True,padx=16,pady=16)
def page(name):
 f=ttk.Frame(tabs,padding=16); tabs.add(f,text=name); return f
home=page("Dashboard"); lp=page("Leads"); ip=page("Income"); wp=page("AI Workbench"); hp=page("Help")
cards=tk.Frame(home); cards.pack(fill="x")
def refresh():
 for w in cards.winfo_children(): w.destroy()
 vals=[("Confirmed income",db.execute("select coalesce(sum(amount),0) from income where paid=1 and currency='BDT'").fetchone()[0]),("Pending income",db.execute("select coalesce(sum(amount),0) from income where paid=0 and currency='BDT'").fetchone()[0]),("Leads",db.execute("select count(*) from leads").fetchone()[0]),("Jobs won",db.execute("select count(*) from leads where status='Won'").fetchone()[0])]
 for label,value in vals:
  c=tk.Frame(cards,bg="white",padx=18,pady=16,highlightbackground="#dce2ec",highlightthickness=1); c.pack(side="left",fill="both",expand=True,padx=5)
  tk.Label(c,text=label,bg="white",fg="#68758a").pack(anchor="w"); tk.Label(c,text=f"৳{value:,.0f}" if isinstance(value,float) else str(value),font=("Segoe UI",20,"bold"),bg="white",fg="#15243b").pack(anchor="w",pady=5)
tk.Label(home,text="Business overview",font=("Segoe UI",18,"bold")).pack(anchor="w",pady=(0,12))
tk.Label(home,text="Daily routine: find 5 relevant businesses • send personalized offers • create a sample • follow up • record real payments.").pack(anchor="w",pady=18)
def tree(parent, cols):
 t=ttk.Treeview(parent,columns=cols,show="headings")
 for c in cols: t.heading(c,text=c); t.column(c,width=125)
 t.pack(fill="both",expand=True,pady=10); return t
tk.Label(lp,text="Add a potential client",font=("Segoe UI",16,"bold")).pack(anchor="w")
lf=ttk.Frame(lp); lf.pack(fill="x",pady=8)
le=[]
for i,(lab,width) in enumerate([("Business",18),("Contact",16),("Service",18),("Status",13),("Follow-up YYYY-MM-DD",19)]):
 ttk.Label(lf,text=lab).grid(row=0,column=i,sticky="w",padx=3)
 w=ttk.Combobox(lf,values=["New","Contacted","Replied","Quoted","Won","Lost"],width=width,state="readonly") if lab=="Status" else ttk.Entry(lf,width=width)
 if lab=="Status": w.set("New")
 w.grid(row=1,column=i,padx=3,pady=4); le.append(w)
lt=tree(lp,("ID","Added","Business","Contact","Service","Status","Follow-up"))
def reload_leads():
 lt.delete(*lt.get_children())
 for row in db.execute("select id,added,business,contact,service,status,followup from leads order by id desc"): lt.insert("","end",values=row)
 refresh()
def add_lead():
 v=[x.get().strip() for x in le]
 if not v[0]: messagebox.showwarning("Missing","Enter a business name."); return
 db.execute("insert into leads(added,business,contact,service,status,followup) values(?,?,?,?,?,?)",(date.today().isoformat(),*v)); db.commit()
 for x in le: x.delete(0,"end")
 le[3].set("New"); reload_leads()
ttk.Button(lf,text="Add lead",command=add_lead).grid(row=1,column=5,padx=5)
pf=ttk.Frame(ip); pf.pack(fill="x")
pe=[]
for i,(lab,width) in enumerate([("Client",17),("Details",22),("Amount",12)]):
 ttk.Label(pf,text=lab).grid(row=0,column=i,sticky="w"); w=ttk.Entry(pf,width=width); w.grid(row=1,column=i,padx=4); pe.append(w)
cur=tk.StringVar(value="BDT"); paid=tk.BooleanVar()
ttk.Combobox(pf,textvariable=cur,values=["BDT","USD"],width=7,state="readonly").grid(row=1,column=3,padx=4)
ttk.Checkbutton(pf,text="Received and verified",variable=paid).grid(row=1,column=4,padx=4)
pt=tree(ip,("ID","Date","Client","Details","Amount","Currency","Status"))
def reload_income():
 pt.delete(*pt.get_children())
 for row in db.execute("select id,added,client,details,amount,currency,case paid when 1 then 'Confirmed' else 'Pending' end from income order by id desc"): pt.insert("","end",values=row)
 refresh()
def add_income():
 try: amount=float(pe[2].get())
 except ValueError: messagebox.showwarning("Invalid amount","Enter a number."); return
 db.execute("insert into income(added,client,details,amount,currency,paid) values(?,?,?,?,?,?)",(date.today().isoformat(),pe[0].get(),pe[1].get(),amount,cur.get(),int(paid.get()))); db.commit()
 for x in pe: x.delete(0,"end")
 reload_income()
ttk.Button(pf,text="Save payment",command=add_income).grid(row=1,column=5,padx=5)
tk.Label(wp,text="AI Workbench",font=("Segoe UI",17,"bold")).pack(anchor="w")
tk.Label(wp,text="Create a prompt, then copy it into ChatGPT.").pack(anchor="w",pady=6)
task=ttk.Combobox(wp,values=["Bangla Facebook caption","Product description","Client outreach message","7-day content plan","Promotional post idea"],width=42); task.set("Bangla Facebook caption"); task.pack(anchor="w",pady=5)
details=tk.Text(wp,height=7); details.pack(fill="x",pady=5)
out=tk.Text(wp,height=9); out.pack(fill="both",expand=True,pady=5)
def prompt():
 out.delete("1.0","end"); out.insert("1.0",f"Act as a careful Bangladeshi small-business marketing assistant.\nTask: {task.get()}\nDetails: {details.get('1.0','end').strip()}\nWrite natural Bangla. Never invent prices, stock, discounts or product features. Use placeholders for missing facts.")
ttk.Button(wp,text="Create prompt",command=prompt).pack(anchor="w")
tk.Label(hp,text="AutoEarn Desktop — Help",font=("Segoe UI",17,"bold")).pack(anchor="w")
tk.Label(hp,text="Your records stay on this computer in %APPDATA%\\AutoEarn\\autoearn.db. This app tracks leads and payments and prepares AI prompts. It does not automatically earn money, connect to Facebook, publish posts, or verify payments. Never enter passwords here.",wraplength=850,justify="left").pack(anchor="w",pady=12)
reload_leads(); reload_income(); root.mainloop(); db.close()
