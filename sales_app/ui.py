import sys, os, tempfile
from datetime import date
from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap, QAction, QFont, QFontDatabase
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from . import db
from .config import DATA_DIR, FONT_PATH, FONT_BOLD_PATH
from .security import encrypt_image, decrypt_image
from .services import calculate_target, period_range, summary, employee_report, export_excel, export_pdf

STYLE = """
QWidget { font-family: Vazirmatn; font-size: 10pt; color:#24332e; }
QMainWindow { background:#f3f6f4; }
QPushButton { background:#176b52; color:white; border:0; border-radius:7px; padding:9px 16px; }
QPushButton:hover { background:#12543f; }
QLineEdit,QComboBox,QDateEdit,QSpinBox { background:white; border:1px solid #d7e1dc; border-radius:6px; padding:7px; }
QTableWidget { background:white; border:1px solid #e1e8e4; gridline-color:#edf1ee; }
QHeaderView::section { background:#e7efeb; padding:8px; border:0; font-weight:bold; }
QTabWidget::pane { border:0; }
QTabBar::tab { background:#e4ece8; padding:10px 18px; margin:3px; border-radius:6px; }
QTabBar::tab:selected { background:#176b52; color:white; }
QLabel#metric { background:white; border:1px solid #e0e9e4; border-radius:10px; padding:14px; font-size:16pt; font-weight:bold; }
"""

def fa_date_edit():
    w=QDateEdit(); w.setCalendarPopup(True); w.setDisplayFormat("yyyy-MM-dd"); w.setDate(date.today()); return w

class LoginDialog(QDialog):
    def __init__(self):
        super().__init__(); self.setWindowTitle("ورود به سامانه"); self.setFixedSize(360,220)
        self.setLayoutDirection(Qt.RightToLeft)
        l=QVBoxLayout(self); l.addWidget(QLabel("سامانه مدیریت فروش",alignment=Qt.AlignCenter))
        self.user=QLineEdit("admin"); self.user.setPlaceholderText("نام کاربری")
        self.pw=QLineEdit(); self.pw.setEchoMode(QLineEdit.Password); self.pw.setPlaceholderText("گذرواژه")
        l.addWidget(self.user); l.addWidget(self.pw)
        info=QLabel("گذرواژه اولیه: ChangeMe123!  — پس از ورود آن را تغییر دهید.")
        info.setWordWrap(True); l.addWidget(info)
        b=QPushButton("ورود"); b.clicked.connect(self.check); l.addWidget(b)
    def check(self):
        if db.login(self.user.text(),self.pw.text()): self.accept()
        else: QMessageBox.warning(self,"خطا","نام کاربری یا گذرواژه اشتباه است.")

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__(); self.setWindowTitle("سامانه مدیریت فروش"); self.resize(1250,820)
        self.setLayoutDirection(Qt.RightToLeft)
        root=QWidget(); self.setCentralWidget(root); layout=QVBoxLayout(root)
        header=QHBoxLayout(); title=QLabel("مدیریت فروش"); title.setStyleSheet("font-size:22pt;font-weight:bold;color:#176b52")
        header.addWidget(title); header.addStretch()
        change=QPushButton("تغییر گذرواژه"); change.clicked.connect(self.change_password); header.addWidget(change)
        layout.addLayout(header)
        self.tabs=QTabWidget(); layout.addWidget(self.tabs)
        self.dashboard=QWidget(); self.tabs.addTab(self.dashboard,"داشبورد")
        self.orders_tab=QWidget(); self.tabs.addTab(self.orders_tab,"سفارش‌ها")
        self.people_tab=QWidget(); self.tabs.addTab(self.people_tab,"کارکنان و واحدها")
        self.reports_tab=QWidget(); self.tabs.addTab(self.reports_tab,"گزارش‌ها")
        self.build_dashboard(); self.build_orders(); self.build_people(); self.build_reports()
        self.refresh_all()

    def build_dashboard(self):
        l=QVBoxLayout(self.dashboard); top=QHBoxLayout()
        self.period=QComboBox(); self.period.addItems(["روزانه","هفتگی","ماهانه","سالانه"])
        self.period.currentTextChanged.connect(self.refresh_dashboard); top.addWidget(QLabel("بازه:")); top.addWidget(self.period); top.addStretch()
        refresh=QPushButton("به‌روزرسانی"); refresh.clicked.connect(self.refresh_dashboard); top.addWidget(refresh); l.addLayout(top)
        cards=QHBoxLayout(); self.metrics=[]
        for label in ["مجموع فروش (تومان)","تعداد سفارش","مجموع هدف","تحقق هدف"]:
            box=QVBoxLayout(); box.addWidget(QLabel(label)); value=QLabel("۰"); value.setObjectName("metric"); box.addWidget(value); cards.addLayout(box); self.metrics.append(value)
        l.addLayout(cards)
        self.chart=FigureCanvasQTAgg(Figure(figsize=(9,4))); l.addWidget(self.chart)
        self.rank=QTableWidget(0,6); self.rank.setHorizontalHeaderLabels(["کارمند","واحد","تعداد سفارش","فروش","هدف","تحقق هدف"]); self.rank.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); l.addWidget(self.rank)

    def refresh_dashboard(self):
        start,end=period_range(self.period.currentText()); s=summary(start,end)
        vals=[f'{s["sales"]:,}',str(s["count"]),f'{s["target"]:,}',f'{s["achievement"]:.1f}%']
        for w,v in zip(self.metrics,vals): w.setText(v)
        rep=employee_report(start,end); self.rank.setRowCount(len(rep))
        for i,x in enumerate(rep):
            for j,v in enumerate([x["name"],x["unit"],x["count"],f'{x["sales"]:,}',f'{x["target"]:,}',f'{x["achievement"]:.1f}%']):
                self.rank.setItem(i,j,QTableWidgetItem(str(v)))
        fig=self.chart.figure; fig.clear(); ax=fig.add_subplot(111)
        labels=[x["name"] for x in rep[:8]]; vals=[x["sales"]/1_000_000 for x in rep[:8]]
        if labels: ax.bar(labels,vals,color="#238466"); ax.set_ylabel("فروش (میلیون تومان)"); ax.tick_params(axis="x",rotation=20)
        else: ax.text(.5,.5,"هنوز سفارشی ثبت نشده است",ha="center",va="center")
        fig.tight_layout(); self.chart.draw()

    def build_orders(self):
        l=QVBoxLayout(self.orders_tab); form=QFormLayout()
        self.emp=QComboBox(); self.order_date=fa_date_edit(); self.price=QSpinBox(); self.price.setMaximum(2_000_000_000); self.price.setSingleStep(100000); self.price.setSuffix(" تومان")
        self.image_path=None; self.image_label=QLabel("تصویری انتخاب نشده است")
        choose=QPushButton("انتخاب تصویر سفارش"); choose.clicked.connect(self.choose_image)
        row=QHBoxLayout(); row.addWidget(choose); row.addWidget(self.image_label)
        form.addRow("کارمند:",self.emp); form.addRow("تاریخ:",self.order_date); form.addRow("مبلغ:",self.price); form.addRow("تصویر:",row)
        add=QPushButton("ثبت سفارش"); add.clicked.connect(self.add_order); form.addRow(add); l.addLayout(form)
        self.orders_table=QTableWidget(0,7); self.orders_table.setHorizontalHeaderLabels(["شناسه","کارمند","واحد","تاریخ","مبلغ","هدف","تصویر"]); self.orders_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); l.addWidget(self.orders_table)
        actions=QHBoxLayout(); delete=QPushButton("حذف سفارش انتخاب‌شده"); delete.clicked.connect(self.delete_order); actions.addWidget(delete); view=QPushButton("نمایش تصویر"); view.clicked.connect(self.view_image); actions.addWidget(view); l.addLayout(actions)

    def choose_image(self):
        p,_=QFileDialog.getOpenFileName(self,"انتخاب تصویر","","Images (*.png *.jpg *.jpeg *.webp)")
        if p: self.image_path=p; self.image_label.setText(os.path.basename(p))

    def add_order(self):
        if self.emp.count()==0: QMessageBox.warning(self,"خطا","ابتدا یک کارمند فعال تعریف کنید."); return
        price=self.price.value()
        if price<=0: QMessageBox.warning(self,"خطا","مبلغ باید بیشتر از صفر باشد."); return
        d=self.order_date.date().toString("yyyy-MM-dd")
        oid=db.add_order(self.emp.currentData(),d,price,calculate_target(price))
        if self.image_path:
            try: db.set_order_image(oid,encrypt_image(self.image_path,oid))
            except Exception as e:
                db.delete_order(oid); QMessageBox.critical(self,"خطای تصویر",str(e)); return
        self.image_path=None; self.image_label.setText("تصویری انتخاب نشده است"); self.price.setValue(0); self.refresh_all()

    def refresh_orders(self):
        rows=db.orders(); self.orders_table.setRowCount(len(rows))
        for i,r in enumerate(rows):
            vals=[r["id"],r["employee_name"],r["unit_name"],r["order_date"],f'{r["price"]:,}',f'{r["target"]:,}',"دارد" if r["image_path"] else "ندارد"]
            for j,v in enumerate(vals): self.orders_table.setItem(i,j,QTableWidgetItem(str(v)))

    def selected_order(self):
        row=self.orders_table.currentRow()
        return int(self.orders_table.item(row,0).text()) if row>=0 else None
    def delete_order(self):
        oid=self.selected_order()
        if oid and QMessageBox.question(self,"تأیید","سفارش حذف شود؟")==QMessageBox.Yes:
            db.delete_order(oid); self.refresh_all()
    def view_image(self):
        oid=self.selected_order()
        if not oid: return
        r=next((x for x in db.orders() if x["id"]==oid),None)
        if not r or not r["image_path"]: QMessageBox.information(self,"تصویر","برای این سفارش تصویری ثبت نشده است."); return
        try:
            raw=decrypt_image(r["image_path"]); pix=QPixmap(); pix.loadFromData(raw)
            dlg=QDialog(self); dlg.setWindowTitle("تصویر سفارش"); lay=QVBoxLayout(dlg)
            lab=QLabel(); lab.setPixmap(pix.scaled(850,650,Qt.KeepAspectRatio,Qt.SmoothTransformation)); lay.addWidget(lab); dlg.exec()
        except Exception as e: QMessageBox.critical(self,"خطا","رمزگشایی تصویر ناموفق بود: "+str(e))

    def build_people(self):
        l=QVBoxLayout(self.people_tab); unitbox=QGroupBox("واحدهای فروش"); ul=QHBoxLayout(unitbox)
        self.unit_name=QLineEdit(); self.unit_name.setPlaceholderText("نام واحد")
        b=QPushButton("افزودن واحد"); b.clicked.connect(self.add_unit); ul.addWidget(self.unit_name); ul.addWidget(b); l.addWidget(unitbox)
        empbox=QGroupBox("افزودن کارمند"); el=QHBoxLayout(empbox)
        self.employee_name=QLineEdit(); self.employee_name.setPlaceholderText("نام کارمند"); self.unit_for_emp=QComboBox()
        eb=QPushButton("افزودن کارمند"); eb.clicked.connect(self.add_employee); el.addWidget(self.employee_name); el.addWidget(self.unit_for_emp); el.addWidget(eb); l.addWidget(empbox)
        self.people_table=QTableWidget(0,4); self.people_table.setHorizontalHeaderLabels(["شناسه","نام کارمند","واحد","وضعیت"]); self.people_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); l.addWidget(self.people_table)
        actions=QHBoxLayout(); de=QPushButton("غیرفعال‌سازی کارمند"); de.clicked.connect(self.deactivate_employee); actions.addWidget(de)
        du=QPushButton("حذف واحد انتخاب‌شده"); du.clicked.connect(self.remove_unit); actions.addWidget(du); l.addLayout(actions)
        self.units_table=QTableWidget(0,2); self.units_table.setHorizontalHeaderLabels(["شناسه","نام واحد"]); self.units_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); l.addWidget(self.units_table)

    def add_unit(self):
        name=self.unit_name.text().strip()
        if not name: return
        try: db.add_unit(name); self.unit_name.clear(); self.refresh_all()
        except Exception as e: QMessageBox.warning(self,"خطا",f"ثبت واحد انجام نشد: {e}")
    def add_employee(self):
        if not self.employee_name.text().strip() or self.unit_for_emp.count()==0: return
        try: db.add_employee(self.employee_name.text(),self.unit_for_emp.currentData()); self.employee_name.clear(); self.refresh_all()
        except Exception as e: QMessageBox.warning(self,"خطا",str(e))
    def deactivate_employee(self):
        row=self.people_table.currentRow()
        if row<0:return
        eid=int(self.people_table.item(row,0).text()); db.set_employee_active(eid,False); self.refresh_all()
    def remove_unit(self):
        row=self.units_table.currentRow()
        if row<0:return
        uid=int(self.units_table.item(row,0).text())
        try: db.delete_unit(uid); self.refresh_all()
        except Exception: QMessageBox.warning(self,"خطا","واحدی که کارمند دارد قابل حذف نیست.")

    def build_reports(self):
        l=QVBoxLayout(self.reports_tab); dates=QHBoxLayout()
        self.report_start=fa_date_edit(); self.report_start.setDate(self.report_start.date().addMonths(-1))
        self.report_end=fa_date_edit(); dates.addWidget(QLabel("از تاریخ:")); dates.addWidget(self.report_start); dates.addWidget(QLabel("تا تاریخ:")); dates.addWidget(self.report_end); l.addLayout(dates)
        self.report_table=QTableWidget(0,6); self.report_table.setHorizontalHeaderLabels(["کارمند","واحد","تعداد","فروش","هدف","تحقق"]); self.report_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); l.addWidget(self.report_table)
        buttons=QHBoxLayout(); b=QPushButton("نمایش گزارش"); b.clicked.connect(self.refresh_report); buttons.addWidget(b)
        ex=QPushButton("خروجی Excel"); ex.clicked.connect(self.save_excel); buttons.addWidget(ex)
        pdf=QPushButton("خروجی PDF"); pdf.clicked.connect(self.save_pdf); buttons.addWidget(pdf); l.addLayout(buttons)

    def report_dates(self):
        return self.report_start.date().toString("yyyy-MM-dd"),self.report_end.date().toString("yyyy-MM-dd")
    def refresh_report(self):
        a,b=self.report_dates(); rep=employee_report(a,b); self.report_table.setRowCount(len(rep))
        for i,x in enumerate(rep):
            vals=[x["name"],x["unit"],x["count"],f'{x["sales"]:,}',f'{x["target"]:,}',f'{x["achievement"]:.1f}%']
            for j,v in enumerate(vals): self.report_table.setItem(i,j,QTableWidgetItem(str(v)))
    def save_excel(self):
        a,b=self.report_dates(); p,_=QFileDialog.getSaveFileName(self,"ذخیره Excel","گزارش-فروش.xlsx","Excel (*.xlsx)")
        if p:
            try: export_excel(p,a,b); QMessageBox.information(self,"انجام شد","فایل Excel ذخیره شد.")
            except Exception as e: QMessageBox.critical(self,"خطا",str(e))
    def save_pdf(self):
        a,b=self.report_dates(); p,_=QFileDialog.getSaveFileName(self,"ذخیره PDF","گزارش-فروش.pdf","PDF (*.pdf)")
        if p:
            try: export_pdf(p,a,b); QMessageBox.information(self,"انجام شد","فایل PDF ذخیره شد.")
            except Exception as e: QMessageBox.critical(self,"خطا",str(e))

    def change_password(self):
        dlg=QDialog(self); dlg.setWindowTitle("تغییر گذرواژه"); f=QFormLayout(dlg)
        old=QLineEdit(); old.setEchoMode(QLineEdit.Password); new=QLineEdit(); new.setEchoMode(QLineEdit.Password)
        f.addRow("گذرواژه فعلی:",old); f.addRow("گذرواژه جدید:",new); b=QPushButton("ذخیره"); f.addRow(b)
        def save():
            if not db.login("admin",old.text()): QMessageBox.warning(dlg,"خطا","گذرواژه فعلی اشتباه است."); return
            if len(new.text())<10: QMessageBox.warning(dlg,"خطا","گذرواژه جدید باید حداقل ۱۰ نویسه باشد."); return
            db.change_password("admin",new.text()); dlg.accept()
        b.clicked.connect(save); dlg.exec()

    def refresh_all(self):
        us=db.units(); self.unit_for_emp.clear()
        for u in us: self.unit_for_emp.addItem(u["name"],u["id"])
        es=db.employees(); self.people_table.setRowCount(len(es))
        for i,e in enumerate(es):
            for j,v in enumerate([e["id"],e["name"],e["unit_name"],"فعال" if e["active"] else "غیرفعال"]):
                self.people_table.setItem(i,j,QTableWidgetItem(str(v)))
        self.units_table.setRowCount(len(us))
        for i,u in enumerate(us):
            self.units_table.setItem(i,0,QTableWidgetItem(str(u["id"]))); self.units_table.setItem(i,1,QTableWidgetItem(u["name"]))
        self.emp.clear()
        for e in db.employees(True): self.emp.addItem(e["name"],e["id"])
        self.refresh_orders(); self.refresh_dashboard(); self.refresh_report()

def run_app():
    db.init_db()
    app=QApplication(sys.argv)
    font_ids=[QFontDatabase.addApplicationFont(str(FONT_PATH)),
              QFontDatabase.addApplicationFont(str(FONT_BOLD_PATH))]
    if -1 in font_ids:
        raise RuntimeError("Vazirmatn font could not be loaded.")
    font_family=QFontDatabase.applicationFontFamilies(font_ids[0])[0]
    app.setFont(QFont(font_family,10)); app.setStyleSheet(STYLE)
    login=LoginDialog()
    if login.exec()!=QDialog.Accepted: return
    window=MainWindow(); window.show()
    sys.exit(app.exec())
