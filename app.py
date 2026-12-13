"""CyberShield — redesigned desktop interface; run python app.py."""
import csv
from datetime import date
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import database as db
import scoring
import report
import dashboard

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / 'reports'
BG = '#f4f5f7'
WHITE = '#ffffff'
INK = '#17191e'
MUTED = '#5d6572'
RED = '#b91c2c'
DARK = '#18191e'
LINE = '#e1e4e9'
FONT = 'Poppins'

class CyberShield(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('CyberShield | Cybersecurity Risk Assessment')
        self.geometry('1180x780')
        self.minsize(850, 560)
        self.configure(bg=BG)
        self.questions = scoring.load_questions(ROOT / 'data/questions.csv')
        db.init_db(ROOT / 'cybershield.db')
        self.org = tk.StringVar()
        self.assessor = tk.StringVar()
        self.day = tk.StringVar(value=date.today().isoformat())
        self.answers = {q: tk.StringVar() for q in self.questions.question_id}
        self.groups = list(self.questions.groupby('category', sort=False))
        self.current = None
        self.history_ids = []
        self.category_index = 0
        self.configure_styles()
        self.build_shell()
        self.build_form()
        self.build_history()
        self.label(self.results, 'Your risk overview', 24, bold=True).pack(anchor='w')
        self.label(self.results, 'Complete an assessment or open a saved one to see your results.', 11, color=MUTED).pack(anchor='w', pady=12)
        for v in self.answers.values():
            v.trace_add('write', self.update_progress)
        self.select_category(0)
        self.show_page('assessment')

    def configure_styles(self):
        style = ttk.Style(self)
        style.theme_use('clam')
        style.configure('.', font=(FONT, 10))
        style.configure('TLabel', background=BG, foreground=INK)
        style.configure('TEntry', padding=9, fieldbackground=WHITE, foreground=INK, bordercolor=LINE)
        style.map('TEntry', bordercolor=[('focus', RED)])
        style.configure('Treeview', background=WHITE, fieldbackground=WHITE, foreground=INK, rowheight=33, borderwidth=0)
        style.configure('Treeview.Heading', background='#eceef1', foreground=INK, font=(FONT, 10, 'bold'), padding=7, relief='flat')
        style.map('Treeview', background=[('selected', '#fbe1e4')], foreground=[('selected', INK)])

    def label(self, parent, text='', size=11, bold=False, color=INK, bg=None, **kw):
        return tk.Label(parent, text=text, font=(FONT, size, 'bold' if bold else 'normal'), fg=color, bg=bg or parent.cget('bg'), justify='left', **kw)

    def button(self, parent, text, command, primary=False, **kw):
        return tk.Button(parent, text=text, command=command, font=(FONT, 10, 'bold'), bg=RED if primary else WHITE, fg=WHITE if primary else INK, activebackground='#991b28' if primary else '#e9ebef', activeforeground=WHITE if primary else INK, relief='flat', bd=0, padx=15, pady=9, cursor='hand2', highlightthickness=0, **kw)

    def card(self, parent, **kw):
        return tk.Frame(parent, bg=WHITE, highlightbackground=LINE, highlightthickness=1, **kw)

    def build_shell(self):
        side = tk.Frame(self, bg=DARK, width=220)
        side.pack(side='left', fill='y'); side.pack_propagate(False)
        brand = tk.Frame(side, bg=DARK); brand.pack(fill='x', padx=19, pady=(26, 24))
        logo = tk.Canvas(brand, width=44, height=50, bg=DARK, highlightthickness=0)
        logo.pack(side='left')
        logo.create_polygon(22,2,41,10,39,29,33,39,22,47,11,39,5,29,3,10, fill=RED, outline='')
        logo.create_line(12,24,19,31,32,16, fill=WHITE, width=4, capstyle='round', joinstyle='round')
        self.label(brand, 'CyberShield', 15, True, WHITE).pack(side='left', padx=5)
        self.label(side, 'WORKSPACE', 9, True, '#a5a8b1').pack(anchor='w', padx=22, pady=(6,12))
        self.nav = {}
        for key, title in [('assessment','01   New assessment'),('dashboard','02   Risk dashboard'),('history','03   History & compare')]:
            b = tk.Button(side, text=title, command=lambda k=key:self.show_page(k), anchor='w', bg=DARK, fg=WHITE, activebackground='#35363d', activeforeground=WHITE, font=(FONT, 11), relief='flat', bd=0, padx=16, pady=13, cursor='hand2')
            b.pack(fill='x', padx=10, pady=3); self.nav[key]=b
        self.label(side,'EDUCATIONAL TOOL',9,True,'#a5a8b1').pack(side='bottom', anchor='w', padx=22, pady=20)
        main = tk.Frame(self,bg=BG); main.pack(side='left',fill='both',expand=True)
        self.label(main,'CYBERSECURITY  /  RISK ASSESSMENT',9,True,MUTED).pack(anchor='w',padx=25,pady=(15,8))
        self.label(main,'Educational model — not an official cybersecurity certification.',9,color=MUTED).pack(side='bottom',pady=7)
        self.host = tk.Frame(main,bg=BG); self.host.pack(fill='both',expand=True,padx=24,pady=(0,5))
        self.pages = {}
        for key in self.nav:
            self.pages[key] = tk.Frame(self.host,bg=BG)
        self.form=self.pages['assessment']; self.results=self.pages['dashboard']; self.history=self.pages['history']

    def show_page(self,key):
        for name,page in self.pages.items():
            page.pack_forget()
            self.nav[name].configure(bg=RED if name==key else DARK)
        self.pages[key].pack(fill='both',expand=True)

    def scroll_area(self,parent):
        outer=tk.Frame(parent,bg=BG); outer.pack(fill='both',expand=True)
        canvas=tk.Canvas(outer,bg=BG,highlightthickness=0)
        scroll=ttk.Scrollbar(outer,orient='vertical',command=canvas.yview)
        scroll.pack(side='right',fill='y'); canvas.pack(side='left',fill='both',expand=True)
        canvas.configure(yscrollcommand=scroll.set)
        inner=tk.Frame(canvas,bg=BG)
        window=canvas.create_window((0,0),window=inner,anchor='nw')
        inner.bind('<Configure>',lambda e:canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.bind('<Configure>',lambda e:canvas.itemconfigure(window,width=e.width))
        def wheel(event):
            canvas.yview_scroll(-1 if event.delta>0 else 1,'units')
        def bind_wheel(widget):
            widget.bind('<MouseWheel>',wheel,add='+')
            for child in widget.winfo_children(): bind_wheel(child)
        return inner, canvas, bind_wheel

    def build_form(self):
        self.label(self.form,'New assessment',24,True).pack(anchor='w')
        self.label(self.form,'Find security gaps in your organization. Answer each question based on current practices.',10,color=MUTED,wraplength=650).pack(anchor='w',pady=(3,12))
        actions=tk.Frame(self.form,bg=BG); actions.pack(side='bottom',fill='x',pady=(8,0))
        self.button(actions,'Import CSV',self.import_csv).pack(side='left')
        self.button(actions,'Clear form',self.clear_form).pack(side='left',padx=8)
        self.button(actions,'Submit assessment',self.submit,True).pack(side='right')
        self.next_btn=self.button(actions,'Next category  >',self.next_category); self.next_btn.pack(side='right',padx=8)
        self.prev_btn=self.button(actions,'<  Back',self.prev_category); self.prev_btn.pack(side='right')
        details=self.card(self.form,padx=12,pady=10); details.pack(fill='x')
        for i,(text,var) in enumerate([('Organization name',self.org),('Your name (assessor)',self.assessor),('Date (YYYY-MM-DD)',self.day)]):
            self.label(details,text,10,True).grid(row=0,column=i,sticky='w',padx=4)
            ttk.Entry(details,textvariable=var,width=15).grid(row=1,column=i,sticky='ew',padx=4,pady=(4,0)); details.columnconfigure(i,weight=1)
        p=tk.Frame(self.form,bg=BG); p.pack(fill='x',pady=(12,6))
        self.progress_label=self.label(p,'',10,True); self.progress_label.pack(side='left')
        self.progress_canvas=tk.Canvas(p,height=7,width=160,bg=LINE,highlightthickness=0); self.progress_canvas.pack(side='right')
        self.category_bar=tk.Frame(self.form,bg=BG); self.category_bar.pack(fill='x',pady=(0,8))
        self.category_buttons=[]
        for i,(category,_) in enumerate(self.groups):
            b=tk.Button(self.category_bar,text=category,font=(FONT,9,'bold'),bg=WHITE,fg=INK,activebackground='#fbe1e4',relief='flat',bd=0,pady=9,wraplength=105,cursor='hand2',command=lambda idx=i:self.select_category(idx))
            b.pack(side='left',fill='both',expand=True,padx=(0,3)); self.category_buttons.append(b)
        self.question_host=tk.Frame(self.form,bg=BG); self.question_host.pack(fill='both',expand=True)

    def update_progress(self,*_):
        count=sum(bool(v.get()) for v in self.answers.values()); total=len(self.answers)
        self.progress_label.configure(text=f'{count} of {total} questions answered')
        self.progress_canvas.delete('all')
        self.progress_canvas.create_rectangle(0,0,160*count/max(total,1),7,fill=RED,outline='')

    def next_category(self):
        self.select_category(min(self.category_index+1,len(self.groups)-1))

    def prev_category(self):
        self.select_category(max(self.category_index-1,0))

    def select_category(self,index):
        self.category_index=index
        for i,b in enumerate(self.category_buttons): b.configure(bg=RED if i==index else WHITE,fg=WHITE if i==index else INK)
        self.prev_btn.configure(state='normal' if index else 'disabled')
        self.next_btn.configure(state='normal' if index<len(self.groups)-1 else 'disabled')
        for child in self.question_host.winfo_children(): child.destroy()
        category,group=self.groups[index]
        body,canvas,bind=self.scroll_area(self.question_host)
        self.label(body,f'{index+1:02d} / {len(self.groups):02d}   {category}',15,True).pack(anchor='w',pady=(0,3))
        self.label(body,'Yes = fully in place   •   Partially = some measures in place   •   Not sure = unknown',9,color=MUTED,wraplength=650).pack(anchor='w',pady=(0,8))
        for i,row in enumerate(group.itertuples(),1):
            c=self.card(body,padx=12,pady=9); c.pack(fill='x',pady=(0,7))
            self.label(c,f'{i:02d}   {row.question}',11,True,wraplength=640).pack(anchor='w')
            if 'MFA' in row.question:
                self.label(c,'MFA means an extra sign-in check, such as a code or authentication app.',9,color=MUTED,wraplength=640).pack(anchor='w',pady=2)
            opts=tk.Frame(c,bg=WHITE); opts.pack(anchor='w',pady=(6,0))
            for value,title in [('Yes','Yes'),('Partially','Partially'),('No','No'),('Unsure','Not sure')]:
                tk.Radiobutton(opts,text=title,value=value,variable=self.answers[row.question_id],indicatoron=False,bg='#f1f2f4',fg=INK,selectcolor='#f6cbd0',activebackground='#fbe1e4',font=(FONT,10),relief='flat',bd=0,padx=13,pady=5,cursor='hand2').pack(side='left',padx=(0,6))
        bind(body); self.update_progress()

    def clear_form(self):
        self.org.set(''); self.assessor.set(''); self.day.set(date.today().isoformat())
        for value in self.answers.values(): value.set('')
        self.select_category(0)

    def submit(self):
        try:
            org, assessor, day = self.org.get().strip(), self.assessor.get().strip(), self.day.get().strip()
            if not org or not assessor: raise ValueError('Enter your organization and your name before submitting.')
            if date.fromisoformat(day).isoformat() != day: raise ValueError('Use YYYY-MM-DD for the date.')
            answers = {q:v.get() for q,v in self.answers.items()}
            missing = [q for q, answer in answers.items() if not answer]
            if missing:
                self.show_page('assessment')
                for i, (_, group) in enumerate(self.groups):
                    if missing[0] in list(group.question_id):
                        self.select_category(i)
                        break
                raise ValueError(f'{len(missing)} of {len(answers)} questions still need an answer. Choose Not sure if you do not know.')
            result = scoring.score_assessment(self.questions,answers)
            recs = scoring.recommend(self.questions,answers)
            self.current = db.save_assessment(org,assessor,day,answers,result)
            self.show_result(org,day,result,recs)
            self.search_org.set(org); self.refresh_history()
        except Exception as exc: messagebox.showerror('Assessment',str(exc),parent=self)

    def import_csv(self):
        path = filedialog.askopenfilename(filetypes=[('CSV files','*.csv')],parent=self)
        if not path: return
        try:
            with open(path,encoding='utf-8-sig',newline='') as f:
                reader = csv.DictReader(f)
                if not {'organization','assessor','date','question_id','answer'}.issubset(reader.fieldnames or []): raise ValueError('Missing required CSV columns.')
                rows = list(reader)
            if not rows: raise ValueError('Empty CSV file.')
            metadata = {(r['organization'],r['assessor'],r['date']) for r in rows}
            if len(metadata)!=1: raise ValueError('All rows must belong to one assessment.')
            answers = {r['question_id']:scoring.clean_answer(r['answer']) for r in rows}
            if len(answers)!=len(rows): raise ValueError('Duplicate question IDs.')
            errors = scoring.validate_answers(self.questions,answers)
            if errors: raise ValueError('\n'.join(errors))
            org,assessor,day = metadata.pop()
            self.org.set(org);self.assessor.set(assessor);self.day.set(day)
            for q,v in self.answers.items(): v.set(answers[q])
            self.submit()
        except Exception as exc: messagebox.showerror('Import failed',str(exc),parent=self)

    def show_result(self,org,day,result,recs):
        for child in self.results.winfo_children(): child.destroy()
        top=tk.Frame(self.results,bg=BG); top.pack(fill='x',pady=(0,12))
        self.label(top,'Risk dashboard',24,True).pack(side='left')
        self.button(top,'Export report',lambda:self.export(org,day,result,recs),True).pack(side='right')
        body,canvas,bind=self.scroll_area(self.results)
        self.label(body,f'{org}  |  {day}',13,True).pack(anchor='w',pady=(0,10))
        metrics=tk.Frame(body,bg=BG); metrics.pack(fill='x')
        for i,(name,value,color) in enumerate([('Overall risk',f"{result['overall']}/100",INK),('Risk level',str(result['level']),RED if result['level'] in ('High','Critical') else INK),('Critical findings',str(len(result['critical_findings'])),RED if result['critical_findings'] else INK)]):
            c=self.card(metrics,padx=12,pady=12); c.grid(row=0,column=i,sticky='nsew',padx=(0,8)); metrics.columnconfigure(i,weight=1)
            self.label(c,name,10,color=MUTED).pack(anchor='w'); self.label(c,value,25,True,color).pack(anchor='w')
        self.label(body,'Higher scores indicate greater risk. The risk level also considers critical findings.',10,color=MUTED,wraplength=650).pack(anchor='w',pady=8)
        if result['escalated']:
            warning=tk.Frame(body,bg='#fbe1e4',padx=12,pady=10); warning.pack(fill='x',pady=(0,8))
            self.label(warning,'High risk: two or more critical security findings were detected.',11,True,RED,wraplength=630).pack(anchor='w')
        chart=self.card(body,padx=14,pady=12); chart.pack(fill='x',pady=(0,10))
        self.label(chart,'Risk by category',15,True).pack(anchor='w')
        self.label(chart,'0% = lowest risk  •  100% = highest risk',9,color=MUTED).pack(anchor='w',pady=(0,9))
        for category,pct in result['category_scores'].items():
            row=tk.Frame(chart,bg=WHITE); row.pack(fill='x',pady=4)
            self.label(row,category,10,width=21,anchor='w').pack(side='left')
            self.label(row,f'{pct:.1f}%',10,True,width=7,anchor='e').pack(side='right')
            bar=tk.Canvas(row,height=13,bg='#eceef1',highlightthickness=0); bar.pack(side='left',fill='x',expand=True,padx=7)
            def draw(e,b=bar,v=float(pct)):
                b.delete('all'); b.create_rectangle(0,0,e.width*max(0,min(v,100))/100,e.height,fill=RED,outline='')
            bar.bind('<Configure>',draw)
        # Preserve the original chart export as a separate project artifact.
        try:
            REPORTS.mkdir(exist_ok=True)
            dashboard.save_chart(result['category_scores'],REPORTS/'risk_chart.png')
        except Exception:
            pass
        if result['critical_findings']:
            findings=self.card(body,padx=14,pady=12); findings.pack(fill='x',pady=(0,10))
            self.label(findings,'Critical issues to review',15,True).pack(anchor='w')
            for q in result['critical_findings']:
                match=self.questions[self.questions.question_id==q]
                text=match.iloc[0]['question'] if len(match) else q
                self.label(findings,f'• {text}',10,wraplength=640).pack(anchor='w',pady=3)
        rec_card=self.card(body,padx=14,pady=12); rec_card.pack(fill='x',pady=(0,10))
        self.label(rec_card,'Recommended next steps',15,True).pack(anchor='w',pady=(0,5))
        for i,rec in enumerate(recs,1): self.label(rec_card,f'{i}. {rec["recommendation"]}',11,wraplength=640).pack(anchor='w',pady=3)
        if not recs:self.label(rec_card,'No recommendations were triggered by these answers.',10,color=MUTED).pack(anchor='w')
        bind(body); self.show_page('dashboard')

    def export(self,org,day,result,recs):
        REPORTS.mkdir(exist_ok=True)
        path=filedialog.asksaveasfilename(parent=self,initialdir=REPORTS,initialfile=f'assessment_{self.current}.csv',defaultextension='.csv',filetypes=[('CSV files','*.csv')])
        if path:
            try:
                report.export_report(org,result,recs,path,date=day)
                messagebox.showinfo('Export','Report saved.',parent=self)
            except Exception as exc: messagebox.showerror('Export',str(exc),parent=self)

    def build_history(self):
        self.label(self.history,'Assessment history',24,True).pack(anchor='w')
        self.label(self.history,'Find saved results and see how risk changes over time.',10,color=MUTED).pack(anchor='w',pady=(3,12))
        body,canvas,bind=self.scroll_area(self.history)
        self.search_org=tk.StringVar()
        top=self.card(body,padx=12,pady=10);top.pack(fill='x')
        self.label(top,'Organization name',10,True).pack(side='left')
        entry=ttk.Entry(top,textvariable=self.search_org,width=20);entry.pack(side='left',fill='x',expand=True,padx=8)
        entry.bind('<Return>',lambda e:self.refresh_history())
        self.button(top,'Search',self.refresh_history,True).pack(side='left')
        self.status=self.label(body,'Search for an organization.',10,color=MUTED);self.status.pack(anchor='w',pady=8)
        cols=('ID','Date','Assessor','Score','Level')
        self.tree=ttk.Treeview(body,columns=cols,show='headings',selectmode='extended',height=6)
        for col in cols:self.tree.heading(col,text=col);self.tree.column(col,width=80,minwidth=45,anchor='w')
        self.tree.pack(fill='x')
        bar=tk.Frame(body,bg=BG);bar.pack(fill='x',pady=8)
        self.button(bar,'Open selected',self.open_history).pack(side='left')
        self.button(bar,'Compare two selected',self.compare_history,True).pack(side='left',padx=8)
        self.label(body,'Compare risk over time',15,True).pack(anchor='w',pady=(8,3))
        self.label(body,'Hold Ctrl and click two rows. Negative change means risk decreased.',10,color=MUTED,wraplength=640).pack(anchor='w')
        self.comparison=ttk.Treeview(body,columns=('Category','Old %','New %','Change'),show='headings',height=6)
        for col in self.comparison['columns']:self.comparison.heading(col,text=col);self.comparison.column(col,width=140,minwidth=60)
        self.comparison.pack(fill='x',pady=8)
        self.compare_status=self.label(body,'',11,True,wraplength=640);self.compare_status.pack(anchor='w')
        bind(body)

    def refresh_history(self):
        try:
            self.tree.delete(*self.tree.get_children());self.comparison.delete(*self.comparison.get_children());self.compare_status.config(text='')
            org=self.search_org.get().strip()
            if not org: self.status.config(text='Enter an organization name.');return
            records=db.get_history(org)
            for r in records.itertuples():self.tree.insert('', 'end',iid=str(r.assessment_id),values=(r.assessment_id,r.date,r.assessor,r.overall_score,r.risk_level))
            self.status.config(text=f'{len(records)} assessment(s) found' if len(records) else f'No assessments found for {org}')
        except Exception as exc:messagebox.showerror('History',str(exc),parent=self)

    def open_history(self):
        try:
            selected=self.tree.selection()
            if len(selected)!=1:raise ValueError('Select one assessment.')
            record=db.get_assessment(int(selected[0]))
            if record is None:raise ValueError('Assessment not found.')
            # Restore saved scores; reconstruct findings and recommendations from the question bank.
            result=scoring.score_assessment(self.questions,record['answers'])
            result.update(category_scores=record['category_scores'],overall=record['overall_score'],level=record['risk_level'])
            self.current=record['assessment_id']
            self.show_result(record['organization'],record['date'],result,scoring.recommend(self.questions,record['answers']))
        except Exception as exc:messagebox.showerror('History',str(exc),parent=self)

    def compare_history(self):
        try:
            selected=self.tree.selection()
            if len(selected)!=2:raise ValueError('Select exactly two assessments.')
            records=sorted([db.get_assessment(int(x)) for x in selected],key=lambda r:(r['date'],r['assessment_id']))
            old,new=records
            result=db.compare(old['assessment_id'],new['assessment_id'])
            self.comparison.delete(*self.comparison.get_children())
            for row in result.itertuples(index=False,name=None):self.comparison.insert('', 'end',values=(row[0],*[f'{float(x):.2f}' for x in row[1:]]))
            self.compare_status.config(text=f"{old['date']} → {new['date']} | Overall: {old['overall_score']} → {new['overall_score']} ({new['overall_score']-old['overall_score']:+} points)")
        except Exception as exc:messagebox.showerror('Compare',str(exc),parent=self)

if __name__=='__main__':
    CyberShield().mainloop()
