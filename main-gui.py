import warnings
warnings.filterwarnings('ignore')
warnings.filterwarnings('ignore',category=DeprecationWarning)
warnings.filterwarnings('ignore',category=UserWarning)
warnings.filterwarnings('ignore',module='PIL')

import os,threading,tkinter as tk
from tkinter import ttk,messagebox
import mysql.connector
from mysql.connector import Error
from main import FaceUPISystemDeepFace

os.environ['TF_ENABLE_ONEDNN_OPTS']='0'
os.environ['TF_CPP_MIN_LOG_LEVEL']='3'
os.environ['TF_USE_LEGACY_KERAS']='1'
os.environ['PYTHONWARNINGS']='ignore'
os.environ['CUDA_VISIBLE_DEVICES']='-1'

class FaceUPIGUI:
    def __init__(self):
        try:
            self.sys=FaceUPISystemDeepFace()
            self.setup()
        except Exception as e:
            print(f"Error initializing GUI:{e}")

    def setup(self):
        try:
            self.root=tk.Tk()
            self.root.title("Face Recognition UPI QR (DeepFace + MySQL)")
            self.root.geometry("550x550")
            self.root.configure(bg="#f0f0f0")
            self.root.resizable(False,False)

            tk.Label(self.root,text="Face Recognition UPI QR System",
                     font=("Arial",18,"bold"),bg="#f0f0f0",fg="#333").pack(pady=20)
            tk.Label(self.root,text="Powered by DeepFace AI & MySQL",
                     font=("Arial",12,"italic"),bg="#f0f0f0",fg="#666").pack(pady=(0,10))

            self.conn_label=tk.Label(self.root,text="Checking MySQL connection...",
                                     font=("Arial",10),bg="#f0f0f0",fg="#666")
            self.conn_label.pack(pady=5)
            self.check_conn()

            tk.Label(self.root,text="Click 'Start Recognition' to begin\nface capture and UPI QR generation",
                     font=("Arial",12),bg="#f0f0f0",fg="#666").pack(pady=15)

            self.start_btn=tk.Button(self.root,text="Start Face Recognition",
                                     font=("Arial",14,"bold"),bg="#4CAF50",fg="white",
                                     padx=30,pady=15,command=self.start,relief="raised",borderwidth=3)
            self.start_btn.pack(pady=20)

            self.status=tk.Label(self.root,text="Ready to start",
                                 font=("Arial",10),bg="#f0f0f0",fg="#888")
            self.status.pack(pady=10)

            self.progress=ttk.Progressbar(self.root,mode='indeterminate',length=300)

            bf=tk.Frame(self.root,bg="#f0f0f0");bf.pack(pady=20)
            tk.Button(bf,text="View Registered Users",font=("Arial",12),bg="#2196F3",fg="white",
                      padx=20,pady=10,command=self.view_db).pack(side="left",padx=10)
            tk.Button(bf,text="Database Settings",font=("Arial",12),bg="#FF9800",fg="white",
                      padx=20,pady=10,command=self.show_settings).pack(side="right",padx=10)

            tk.Button(self.root,text="Exit Application",font=("Arial",12),bg="#f44336",fg="white",
                      padx=20,pady=10,command=self.root.quit).pack(pady=20)

            tk.Label(self.root,text="© 2024 Face Recognition UPI System - Secure & Fast",
                     font=("Arial",8),bg="#f0f0f0",fg="#aaa").pack(side="bottom",pady=10)
        except Exception as e:
            print(f"Error setting up GUI:{e}")

    def check_conn(self):
        try:
            conn=self.sys.get_database_connection()
            if conn:
                self.conn_label.config(text="MySQL Connected Successfully",fg="green")
                conn.close()
            else:
                self.conn_label.config(text="MySQL Connection Failed",fg="red")
        except Exception as e:
            print(f"Error checking database connection:{e}")
            self.conn_label.config(text="MySQL Connection Error",fg="red")

    def show_settings(self):
        try:
            w=tk.Toplevel(self.root)
            w.title("Database Settings")
            w.geometry("450x350")
            w.configure(bg="#f0f0f0")
            w.grab_set()
            tk.Label(w,text="MySQL Database Configuration",font=("Arial",14,"bold"),bg="#f0f0f0").pack(pady=20)
            info=f"""
Current Settings:
• Host: {self.sys.db_config['host']}
• User: {self.sys.db_config['user']}
• Database: {self.sys.db_config['database']}
• Password: {'*'*len(self.sys.db_config['password']) if self.sys.db_config['password'] else 'Not Set'}

Note: To change settings, modify db_config in main.py and restart.

System Information:
• Face Recognition: DeepFace (Facenet)
• Database: MySQL
• Python: 3.10+
• TensorFlow: stability optimized
"""
            tk.Label(w,text=info,font=("Arial",10),bg="#f0f0f0",justify="left").pack(pady=20,padx=20)
            bf=tk.Frame(w,bg="#f0f0f0");bf.pack(pady=20)
            tk.Button(bf,text="Test Connection",command=self.test_conn,bg="#2196F3",fg="white",padx=20).pack(side="left",padx=10)
            tk.Button(bf,text="Refresh Status",command=self.check_conn,bg="#4CAF50",fg="white",padx=20).pack(side="left",padx=10)
            tk.Button(bf,text="Close",command=w.destroy,bg="#f44336",fg="white",padx=20).pack(side="left",padx=10)
        except Exception as e:
            print(f"Error showing settings:{e}")
            messagebox.showerror("Error",f"Could not open settings:{e}")

    def test_conn(self):
        try:
            conn=self.sys.get_database_connection()
            if conn:
                try:
                    cur=conn.cursor()
                    cur.execute("SELECT COUNT(*) FROM users")
                    n=cur.fetchone()[0]
                    cur.close()
                    messagebox.showinfo("Success",f"Database connection successful!\nRegistered users:{n}")
                except Exception as e:
                    messagebox.showwarning("Warning",f"Connection OK, but table issue:{e}")
                finally:
                    conn.close()
            else:
                messagebox.showerror("Error","Failed to connect to database!")
        except Exception as e:
            print(f"Error testing connection:{e}")
            messagebox.showerror("Error",f"Connection test failed:{e}")

    def start(self):
        try:
            self.start_btn.config(state="disabled",text="Processing...")
            self.status.config(text="Initializing camera and AI models...")
            self.progress.pack(pady=10);self.progress.start()
            t=threading.Thread(target=self.run_flow);t.daemon=True;t.start()
        except Exception as e:
            print(f"Error starting recognition:{e}")
            self.reset()

    def run_flow(self):
        try:
            self.sys.run()
        except Exception as e:
            print(f"Error during recognition:{e}")
            messagebox.showerror("Error",f"An error occurred:{e}")
        finally:
            self.root.after(0,self.reset)

    def reset(self):
        try:
            self.progress.stop();self.progress.pack_forget()
            self.start_btn.config(state="normal",text="Start Face Recognition")
            self.status.config(text="Ready to start")
        except Exception as e:
            print(f"Error resetting GUI:{e}")

    def view_db(self):
        try:
            w=tk.Toplevel(self.root)
            w.title("Registered Users - MySQL Database")
            w.geometry("850x500")
            w.grab_set()
            tk.Label(w,text="Registered Users Database",font=("Arial",16,"bold")).pack(pady=10)
            frame=tk.Frame(w);frame.pack(fill="both",expand=True,padx=20,pady=10)
            tree=ttk.Treeview(frame,columns=('ID','Name','UPI','Date'),show='headings')
            tree.heading('ID',text='User ID');tree.heading('Name',text='Full Name')
            tree.heading('UPI',text='UPI ID');tree.heading('Date',text='Registration Date')
            tree.column('ID',width=80);tree.column('Name',width=150)
            tree.column('UPI',width=200);tree.column('Date',width=200)
            sb=ttk.Scrollbar(frame,orient="vertical",command=tree.yview)
            tree.configure(yscrollcommand=sb.set)
            tree.pack(side="left",fill="both",expand=True);sb.pack(side="right",fill="y")
            try:
                conn=self.sys.get_database_connection()
                if conn:
                    cur=conn.cursor()
                    cur.execute("SELECT id,name,upi_id,registration_date FROM users ORDER BY registration_date DESC")
                    rows=cur.fetchall()
                    if rows:
                        for r in rows:
                            r=list(r)
                            if len(r)>3:r[3]=r[3].strftime("%Y-%m-%d %H:%M:%S")
                            tree.insert('', 'end', values=r)
                    else:
                        tk.Label(frame,text="No users registered yet",font=("Arial",12),fg="#666").pack(pady=50)
                    cur.close();conn.close()
            except Error as e:
                messagebox.showerror("Error",f"Could not load database:{e}")
            bf=tk.Frame(w);bf.pack(pady=15)
            tk.Button(bf,text="Refresh",command=lambda:self.refresh(tree),
                      font=("Arial",10),bg="#4CAF50",fg="white",padx=15).pack(side="left",padx=5)
            tk.Button(bf,text="Export",command=lambda:messagebox.showinfo("Export","Export feature coming soon!"),
                      font=("Arial",10),bg="#FF9800",fg="white",padx=15).pack(side="left",padx=5)
            tk.Button(bf,text="Close",command=w.destroy,
                      font=("Arial",10),bg="#f44336",fg="white",padx=15).pack(side="left",padx=5)
        except Exception as e:
            print(f"Error viewing database:{e}")
            messagebox.showerror("Error",f"Could not open database view:{e}")

    def refresh(self,tree):
        try:
            for i in tree.get_children():tree.delete(i)
            conn=self.sys.get_database_connection()
            if conn:
                cur=conn.cursor()
                cur.execute("SELECT id,name,upi_id,registration_date FROM users ORDER BY registration_date DESC")
                rows=cur.fetchall()
                for r in rows:
                    r=list(r)
                    if len(r)>3:r[3]=r[3].strftime("%Y-%m-%d %H:%M:%S")
                    tree.insert('','end',values=r)
                cur.close();conn.close()
                messagebox.showinfo("Success","Database refreshed successfully!")
        except Error as e:
            print(f"Error refreshing database:{e}")
            messagebox.showerror("Error",f"Could not refresh database:{e}")

    def run(self):
        try:
            self.root.mainloop()
        except Exception as e:
            print(f"Error running GUI:{e}")

if __name__=="__main__":
    try:
        app=FaceUPIGUI();app.run()
    except Exception as e:
        print(f"Failed to start GUI application:{e}")
