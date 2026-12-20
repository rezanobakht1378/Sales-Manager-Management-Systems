from datetime import date, timedelta
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from . import db
from .config import FONT_PATH, FONT_BOLD_PATH

def calculate_target(price: int) -> int:
    if price > 7_000_000:
        return 2 * int(price / 2)
    return int(price / 4)

def period_range(period):
    today = date.today()
    if period == "روزانه": start=today
    elif period == "هفتگی": start=today-timedelta(days=today.weekday())
    elif period == "ماهانه": start=today.replace(day=1)
    else: start=today.replace(month=1,day=1)
    return start.isoformat(), today.isoformat()

def summary(start, end):
    rows=db.orders(start,end)
    sales=sum(r["price"] for r in rows)
    target=sum(r["target"] for r in rows)
    return {"sales":sales,"target":target,"count":len(rows),
            "achievement": (sales/target*100 if target else 0)}

def employee_report(start,end):
    rows=db.orders(start,end)
    result={}
    for r in rows:
        x=result.setdefault(r["employee_id"],{"name":r["employee_name"],"unit":r["unit_name"],
             "sales":0,"target":0,"count":0})
        x["sales"]+=r["price"]; x["target"]+=r["target"]; x["count"]+=1
    for x in result.values():
        x["achievement"]=x["sales"]/x["target"]*100 if x["target"] else 0
    return sorted(result.values(),key=lambda x:x["sales"],reverse=True)

def export_excel(path,start,end):
    wb=Workbook(); ws=wb.active; ws.title="گزارش فروش"
    ws.append(["نام کارمند","واحد","تعداد سفارش","مجموع فروش (تومان)","مجموع هدف","تحقق هدف (%)"])
    for x in employee_report(start,end):
        ws.append([x["name"],x["unit"],x["count"],x["sales"],x["target"],round(x["achievement"],1)])
    for cell in ws[1]:
        cell.font=Font(bold=True,color="FFFFFF"); cell.fill=PatternFill("solid",fgColor="245B4A")
        cell.alignment=Alignment(horizontal="center")
    ws.freeze_panes="A2"; ws.auto_filter.ref=ws.dimensions
    for col in ws.columns:
        ws.column_dimensions[col[0].column_letter].width=min(max(max(len(str(c.value or "")) for c in col)+3,14), thirty:=34)
    detail=wb.create_sheet("سفارش‌ها")
    detail.append(["شناسه","کارمند","واحد","تاریخ","مبلغ (تومان)","هدف"])
    for r in db.orders(start,end):
        detail.append([r["id"],r["employee_name"],r["unit_name"],r["order_date"],r["price"],r["target"]])
    for cell in detail[1]:
        cell.font=Font(bold=True,color="FFFFFF"); cell.fill=PatternFill("solid",fgColor="245B4A")
    for col in detail.columns: detail.column_dimensions[col[0].column_letter].width=20
    wb.save(path)

def export_pdf(path,start,end):
    styles=getSampleStyleSheet()
    font_candidates=[
        FONT_PATH,Path("C:/Windows/Fonts/tahoma.ttf"),Path("C:/Windows/Fonts/arial.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")]
    font=next((p for p in font_candidates if p.exists()),None)
    if font:
        pdfmetrics.registerFont(TTFont("Persian",str(font)))
        bold_font=FONT_BOLD_PATH if FONT_BOLD_PATH.exists() else font
        pdfmetrics.registerFont(TTFont("Persian-Bold",str(bold_font)))
        style=ParagraphStyle("Persian",parent=styles["Normal"],fontName="Persian",fontSize=9,leading=14)
        title=ParagraphStyle("TitleFa",parent=style,fontName="Persian-Bold",fontSize=15,leading=20)
    else:
        style=styles["Normal"]; title=styles["Title"]
    def rtl(s):
        try:
            import arabic_reshaper
            from bidi.algorithm import get_display
            return get_display(arabic_reshaper.reshape(str(s)))
        except Exception: return str(s)
    doc=SimpleDocTemplate(path,pagesize=landscape(A4),rightMargin=28,leftMargin=28)
    data=[[rtl("کارمند"),rtl("واحد"),rtl("تعداد سفارش"),rtl("مجموع فروش"),rtl("مجموع هدف"),rtl("تحقق هدف")]]
    for x in employee_report(start,end):
        data.append([rtl(x["name"]),rtl(x["unit"]),x["count"],f'{x["sales"]:,}',f'{x["target"]:,}',f'{x["achievement"]:.1f}%'])
    table=Table(data,repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#245B4A")),
        ("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.4,colors.grey),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F1F5F3")]),
        ("ALIGN",(0,0),(-1,-1),"CENTER"),("FONTNAME",(0,0),(-1,-1),"Persian" if font else "Helvetica"),
        ("FONTSIZE",(0,0),(-1,-1),9),("BOTTOMPADDING",(0,0),(-1,-1),8),("TOPPADDING",(0,0),(-1,-1),8)
    ]))
    doc.build([Paragraph(rtl("گزارش عملکرد فروش"),title),Spacer(1,12),
               Paragraph(rtl(f"بازه گزارش: {start} تا {end}"),style),Spacer(1,10),table])
