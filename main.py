import warnings
warnings.filterwarnings('ignore')
warnings.filterwarnings('ignore',category=DeprecationWarning)
warnings.filterwarnings('ignore',category=UserWarning)
warnings.filterwarnings('ignore',module='PIL')

import os,cv2,qrcode,pickle,tempfile
import numpy as np
import mysql.connector
from deepface import DeepFace
from mysql.connector import Error
from datetime import datetime
import tkinter as tk
from tkinter import messagebox
from PIL import Image,ImageTk

os.environ['TF_ENABLE_ONEDNN_OPTS']='0'
os.environ['TF_CPP_MIN_LOG_LEVEL']='3'
os.environ['TF_USE_LEGACY_KERAS']='1'
os.environ['PYTHONWARNINGS']='ignore'
os.environ['CUDA_VISIBLE_DEVICES']='-1'

class FaceUPI:
    def __init__(self):
        self.db={'host':'localhost','user':'root','password':'ansh2006','database':'face_upi_system'}
        self.faces=[];self.ids=[]
        self.load_faces()

    def connect_db(self):
        try:
            conn=mysql.connector.connect(**self.db)
            if conn.is_connected():return conn
        except Error as e:
            try:messagebox.showerror("DB Error",f"Cannot connect: {e}")
            except:pass
            return None

    def load_faces(self):
        conn=self.connect_db()
        if not conn:return
        try:
            cur=conn.cursor()
            cur.execute("SELECT id,face_encoding FROM users")
            data=cur.fetchall()
            self.faces=[];self.ids=[]
            for uid,blob in data:
                try:
                    enc=pickle.loads(blob)
                    self.faces.append(enc);self.ids.append(uid)
                except:continue
        except Error as e:print(f"Face load error:{e}")
        finally:
            if conn and conn.is_connected():
                cur.close();conn.close()

    def encode_face(self,img):
        try:
            res=DeepFace.represent(img_path=img,model_name="Facenet",detector_backend="opencv",enforce_detection=False)
            if res:return np.array(res[0]["embedding"])
        except:return None
        return None

    def capture(self):
        cap=None;ok=False;enc=None
        try:
            cap=cv2.VideoCapture(0)
            if not cap.isOpened():return False,None
            cascade=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
            while True:
                r,f=cap.read()
                if not r:break
                g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
                faces=cascade.detectMultiScale(g,1.3,5)
                for(x,y,w,h) in faces:cv2.rectangle(f,(x,y),(x+w,y+h),(0,255,0),2)
                cv2.imshow('Face Capture',f)
                k=cv2.waitKey(1)&0xFF
                if k==27:break
                elif k==32 and len(faces)>0:
                    p=os.path.join(tempfile.gettempdir(),"tmp.jpg")
                    cv2.imwrite(p,f)
                    enc=self.encode_face(p)
                    if os.path.exists(p):os.remove(p)
                    if enc is not None:ok=True;break
        except Exception as e:print(f"Capture error:{e}")
        finally:
            if cap:cap.release()
            cv2.destroyAllWindows()
        return ok,enc

    def match_face(self,u):
        if not self.faces:return None
        try:
            scores=[]
            for k in self.faces:
                d=np.dot(u,k);n1=np.linalg.norm(u);n2=np.linalg.norm(k)
                s=d/(n1*n2) if n1 and n2 else 0
                scores.append(s)
            best=max(scores)
            if best>0.6:return self.ids[scores.index(best)]
        except:return None
        return None

    def input_box(self,title,prompt):
        try:
            w=tk.Toplevel();w.title(title);w.geometry("400x150");w.grab_set()
            x=(w.winfo_screenwidth()//2)-200;y=(w.winfo_screenheight()//2)-75
            w.geometry(f"400x150+{x}+{y}")
            val={"v":None}
            tk.Label(w,text=prompt,font=("Arial",12)).pack(pady=20)
            e=tk.Entry(w,font=("Arial",12),width=30);e.pack(pady=10);e.focus()
            def ok():val["v"]=e.get();w.destroy()
            def cancel():w.destroy()
            tk.Button(w,text="OK",command=ok,bg="#4CAF50",fg="white").pack(side="left",padx=50,pady=10)
            tk.Button(w,text="Cancel",command=cancel,bg="#f44336",fg="white").pack(side="right",padx=50,pady=10)
            e.bind('<Return>',lambda x:ok());w.bind('<Escape>',lambda x:cancel())
            w.wait_window();return val["v"]
        except:return None

    def register(self,enc):
        r=tk.Tk();r.withdraw();r.lift();r.attributes('-topmost',True)
        try:
            name=self.input_box("Register","Enter your name:")
            if not name:return False
            upi=self.input_box("Register","Enter your UPI ID:")
            if not upi or "@"not in upi:return False
            conn=self.connect_db()
            if not conn:return False
            try:
                cur=conn.cursor()
                blob=pickle.dumps(enc);now=datetime.now()
                sql="INSERT INTO users(name,upi_id,face_encoding,registration_date) VALUES(%s,%s,%s,%s)"
                cur.execute(sql,(name.strip(),upi.strip(),blob,now))
                conn.commit();uid=cur.lastrowid
                self.load_faces();messagebox.showinfo("Success",f"{name} registered!")
                return uid
            except Exception as e:print(f"DB reg error:{e}");return False
            finally:
                if conn and conn.is_connected():cur.close();conn.close()
        finally:
            try:r.after(100,r.destroy)
            except:pass

    def get_upi(self,uid):
        conn=self.connect_db()
        if not conn:return None
        try:
            cur=conn.cursor()
            cur.execute("SELECT name,upi_id FROM users WHERE id=%s",(uid,))
            return cur.fetchone()
        except:return None
        finally:
            if conn and conn.is_connected():cur.close();conn.close()

    def make_qr(self,upi,name):
        try:
            url=f"upi://pay?pa={upi}&pn={name}&cu=INR"
            qr=qrcode.QRCode(version=1,error_correction=qrcode.constants.ERROR_CORRECT_L,box_size=10,border=4)
            qr.add_data(url);qr.make(fit=True)
            img=qr.make_image(fill_color="black",back_color="white")
            f=f"upi_qr_{name.replace(' ','_')}.png";img.save(f);return f
        except:return None

    def show_qr(self,f,name,upi):
        try:
            w=tk.Toplevel();w.title(f"UPI QR-{name}");w.geometry("400x500")
            img=Image.open(f).resize((300,300),Image.Resampling.LANCZOS)
            p=ImageTk.PhotoImage(img)
            tk.Label(w,text=f"UPI QR for {name}",font=("Arial",14,"bold")).pack(pady=10)
            tk.Label(w,image=p).pack(pady=10)
            tk.Label(w,text=f"UPI ID:{upi}",font=("Arial",12)).pack(pady=5)
            tk.Label(w,text="Scan to pay",font=("Arial",10)).pack(pady=5)
            tk.Button(w,text="Close",command=w.destroy,font=("Arial",12),bg="#ff4444",fg="white").pack(pady=20)
            w.qr_photo=p;w.mainloop()
        except:pass

    def run(self):
        print("=== Face UPI Payment ===")
        conn=self.connect_db()
        if not conn:return
        conn.close()
        ok,enc=self.capture()
        if not ok:return
        uid=self.match_face(enc)
        if uid:
            data=self.get_upi(uid)
            if data:
                name,upi=data;print(f"Welcome back {name}")
                f=self.make_qr(upi,name)
                if f:root=tk.Tk();root.withdraw();self.show_qr(f,name,upi);root.destroy()
        else:
            uid=self.register(enc)
            if uid:
                data=self.get_upi(uid)
                if data:
                    name,upi=data;f=self.make_qr(upi,name)
                    if f:root=tk.Tk();root.withdraw();self.show_qr(f,name,upi);root.destroy()

if __name__=="__main__":
    try:FaceUPI().run()
    except Exception as e:print(f"Start error:{e}")
