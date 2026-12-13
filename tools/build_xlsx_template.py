"""Genera rumbo-template.xlsx: plantilla con estilo que la app llena con los datos del usuario.
Las filas 'patrón' de cada tabla solo llevan estilos; la app (excel-export.js) escribe las filas reales."""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import DataBarRule, FormulaRule
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.chart import BarChart, DoughnutChart, LineChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.series import SeriesLabel
from openpyxl.utils import get_column_letter as L
from openpyxl.workbook.properties import CalcProperties

F='Montserrat'
NAVY='0F1B2D';BLUE='2563EB';GREEN='16A34A';ORANGE='D97706';PURPLE='7C3AED';TEAL='0D9488';RED='DC2626';GREY='EFEFEF';MUTE='6B7280'
LIGHT={'blue':'DBE7FB','green':'D6F1DF','orange':'FCEBCF','purple':'E6DEFA','teal':'CDEFEA','red':'F8D7D7','grey':'F3F4F6','navy':'E3E7ED'}
MONEY='"$"#,##0.00;[Red]-"$"#,##0.00;"-"'
PCT='0%;[Red]-0%;"-"'
thin=Side(style='thin',color='D9DDE3');B_ALL=Border(left=thin,right=thin,top=thin,bottom=thin);B_BOT=Border(bottom=thin)
def fill(c):return PatternFill('solid',fgColor=c)
def font(sz=10,b=False,c=NAVY,i=False):return Font(name=F,size=sz,bold=b,color=c,italic=i)
CEN=Alignment(horizontal='center',vertical='center',wrap_text=True);LEFT=Alignment(horizontal='left',vertical='center',indent=1);RIGHT=Alignment(horizontal='right',vertical='center')

wb=openpyxl.Workbook()
wb.calculation=CalcProperties(fullCalcOnLoad=True)
def sheet(name,first=False,tab=None):
    ws=wb.active if first else wb.create_sheet(name)
    ws.title=name;ws.sheet_view.showGridLines=False
    if tab:ws.sheet_properties.tabColor=tab
    ws.column_dimensions['A'].width=2.5
    return ws
def put(ws,ref,v=None,f=None,fl=None,al=None,nf=None,br=None):
    c=ws[ref]
    if v is not None:c.value=v
    if f:c.font=f
    if fl:c.fill=fill(fl)
    if al:c.alignment=al
    if nf:c.number_format=nf
    if br:c.border=br
    return c
def band(ws,rng,v,color,txt='FFFFFF',sz=10):
    ws.merge_cells(rng);a=rng.split(':')[0]
    put(ws,a,v,font(sz,True,txt),color,CEN)
    for row in ws[rng]:
        for c in row:c.fill=fill(color)
def header(ws,title,subtitle,width_to='M'):
    ws.row_dimensions[1].height=8
    ws.merge_cells('B2:E3');put(ws,'B2','RUMBO',Font(name=F,size=26,bold=True,color=BLUE),al=Alignment(vertical='center'))
    ws.merge_cells('F2:'+width_to+'2');put(ws,'F2',title,font(15,True),al=Alignment(vertical='bottom'))
    ws.merge_cells('F3:'+width_to+'3');put(ws,'F3',subtitle,font(9,False,MUTE,True),al=Alignment(vertical='top'))
    ws.row_dimensions[2].height=24;ws.row_dimensions[3].height=18
    for col in range(2,openpyxl.utils.column_index_from_string(width_to)+1):
        ws.cell(4,col).border=Border(bottom=Side(style='medium',color=BLUE))
    ws.row_dimensions[4].height=6
def card(ws,col,row,label,formula,color,light,nf=MONEY,caption=''):
    c1=L(col);c2=L(col+1)
    band(ws,f'{c1}{row}:{c2}{row}',label,color,sz=9)
    ws.merge_cells(f'{c1}{row+1}:{c2}{row+1}')
    put(ws,f'{c1}{row+1}',formula,Font(name=F,size=16,bold=True,color=color),light,CEN,nf)
    ws[f'{c2}{row+1}'].fill=fill(light)
    ws.merge_cells(f'{c1}{row+2}:{c2}{row+2}')
    put(ws,f'{c1}{row+2}',caption,font(8,False,MUTE,True),light,CEN);ws[f'{c2}{row+2}'].fill=fill(light)
def th(ws,row,cols,labels,color=NAVY):
    for c,l in zip(cols,labels):put(ws,f'{c}{row}',l,font(9,True,'FFFFFF'),color,CEN,br=B_ALL)
    ws.row_dimensions[row].height=30
def pattern(ws,row,specs,band_fill=None):
    """specs: {col:(nf,align,font)}; deja la fila con estilo (la app la replica)."""
    for col,(nf,al,fn) in specs.items():
        c=ws[f'{col}{row}'];c.number_format=nf or 'General';c.alignment=al;c.font=fn;c.border=B_BOT
        if band_fill:c.fill=fill(band_fill)
MV="Movimientos!$D$5:$D$20000";MB="Movimientos!$B$5:$B$20000";MC="Movimientos!$C$5:$C$20000";MK="Movimientos!$G$5:$G$20000"

# ================= RESUMEN (anual) =================
R=sheet('Resumen',True,BLUE)
for c,w in zip('BCDEFGHIJKLMN',[16,14,14,14,14,14,14,4,16,14,14,14,4]):R.column_dimensions[c].width=w
header(R,'Mi dashboard anual','Todo se calcula solo a partir de la hoja Movimientos. Cambia el año para ver otro.')
R.merge_cells('B5:H5');put(R,'B5','',font(8,True,MUTE),al=Alignment(vertical='center'))   # nombre y fecha (la app lo llena)
put(R,'B6','AÑO ▼',font(9,True,MUTE),al=LEFT);put(R,'C6',2026,font(14,True,BLUE),LIGHT['blue'],CEN,'0',B_ALL)
dv=DataValidation(type='list',formula1='"2024,2025,2026,2027,2028,2029,2030"',allow_blank=False);R.add_data_validation(dv);dv.add('C6')
put(R,'D6','← elige el año',font(8,False,MUTE,True),al=LEFT)
# tabla mensual
th(R,12,'BCDEFGH',['MES','INGRESOS','GASTOS','PAGOS A DEUDAS','AHORRO NETO','TE QUEDÓ','% AHORRO'])
MESES=['Enero','Febrero','Marzo','Abril','Mayo','Junio','Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre']
R.column_dimensions['O'].hidden=True
for i,m in enumerate(MESES):
    r=13+i
    put(R,f'O{r}',f'=$C$6*100+{i+1}')
    put(R,f'B{r}',m,font(10,True),al=LEFT,br=B_BOT)
    for col,t in zip('CDE',['Ingreso','Gasto','Deuda']):
        put(R,f'{col}{r}',f'=SUMIFS({MV},{MB},"{t}",{MK},$O{r})',font(10),nf=MONEY,br=B_BOT)
    put(R,f'F{r}',f'=SUMIFS({MV},{MB},"Ahorro",{MK},$O{r})-SUMIFS({MV},{MB},"Retiro",{MK},$O{r})',font(10,c=TEAL),nf=MONEY,br=B_BOT)
    put(R,f'G{r}',f'=C{r}-D{r}-E{r}-F{r}',font(10,True),nf=MONEY,br=B_BOT)
    put(R,f'H{r}',f'=IF(C{r}>0,F{r}/C{r},0)',font(10),nf=PCT,al=CEN,br=B_BOT)
    if i%2:
        for col in 'BCDEFGH':R[f'{col}{r}'].fill=fill(LIGHT['grey'])
for col,f in zip('BCDEFGH',['TOTAL AÑO','=SUM(C13:C24)','=SUM(D13:D24)','=SUM(E13:E24)','=SUM(F13:F24)','=SUM(G13:G24)','=IF(C25>0,F25/C25,0)']):
    put(R,f'{col}25',f,font(10,True,'FFFFFF'),NAVY,CEN if col in 'BH' else RIGHT,PCT if col=='H' else MONEY)
# tarjetas
card(R,2,8,'INGRESOS','=C25',GREEN,LIGHT['green'],caption='recibido en el año')
card(R,4,8,'GASTOS','=D25',ORANGE,LIGHT['orange'],caption='gastado en el año')
card(R,6,8,'A DEUDAS','=E25',PURPLE,LIGHT['purple'],caption='pagado a tus deudas')
card(R,10,8,'AHORRO','=F25',TEAL,LIGHT['teal'],caption='guardado en tus metas')
card(R,12,8,'TASA DE AHORRO','=H25',BLUE,LIGHT['blue'],PCT,'meta sana: 10–20%')
put(R,'J6','DEUDA PENDIENTE',font(8,True,MUTE),al=RIGHT);R.merge_cells('K6:L6');put(R,'K6','=Deudas!$D$2',Font(name=F,size=13,bold=True,color=PURPLE),LIGHT['purple'],CEN,MONEY)
# distribucion (para la dona)
band(R,'J12:L12','¿A DÓNDE FUE TU DINERO?',NAVY,sz=9)
for i,(lab,f,c) in enumerate([('Gastos','=D25',ORANGE),('Deudas','=E25',PURPLE),('Ahorro','=MAX(0,F25)',TEAL),('Te quedó','=MAX(0,G25)',GREEN)]):
    r=13+i;R.merge_cells(f'J{r}:K{r}');put(R,f'J{r}',lab,font(10,True,c),al=LEFT,br=B_BOT);put(R,f'L{r}',f,font(10),nf=MONEY,br=B_BOT)
# graficos
ch=BarChart();ch.type='col';ch.grouping='clustered';ch.title='Ingresos vs gastos por mes';ch.height=7.5;ch.width=17
ch.add_data(Reference(R,min_col=3,max_col=4,min_row=12,max_row=24),titles_from_data=True);ch.set_categories(Reference(R,min_col=2,min_row=13,max_row=24))
ch.series[0].graphicalProperties.solidFill=GREEN;ch.series[1].graphicalProperties.solidFill=ORANGE
for s in ch.series:s.graphicalProperties.line.noFill=True
ch.y_axis.numFmt='"$"#,##0';ch.y_axis.majorGridlines=None
R.add_chart(ch,'B28')
d=DoughnutChart();d.title='Distribución del año';d.height=7.5;d.width=10;d.holeSize=55
d.add_data(Reference(R,min_col=12,min_row=13,max_row=16));d.set_categories(Reference(R,min_col=10,min_row=13,max_row=16))
from openpyxl.chart.series import DataPoint
for i,c in enumerate([ORANGE,PURPLE,TEAL,GREEN]):
    pt=DataPoint(idx=i);pt.graphicalProperties.solidFill=c;d.series[0].dPt.append(pt)
d.dataLabels=DataLabelList();d.dataLabels.showPercent=True;d.dataLabels.showVal=False;d.dataLabels.showCatName=False;d.dataLabels.showSerName=False;d.dataLabels.showLeaderLines=False
R.add_chart(d,'J18')
ln=LineChart();ln.title='Ahorro y lo que te quedó, mes a mes';ln.height=7.5;ln.width=17
ln.add_data(Reference(R,min_col=6,max_col=7,min_row=12,max_row=24),titles_from_data=True);ln.set_categories(Reference(R,min_col=2,min_row=13,max_row=24))
ln.series[0].graphicalProperties.line.solidFill=TEAL;ln.series[1].graphicalProperties.line.solidFill=BLUE
for s in ln.series:s.graphicalProperties.line.width=28000;s.smooth=False
ln.y_axis.numFmt='"$"#,##0';ln.y_axis.majorGridlines=None
R.add_chart(ln,'B44')

# ================= MES =================
M=sheet('Mes',tab=GREEN)
for c,w in zip('BCDEFGHIJKLM',[29,14,11,14,14,14,12,15,3,14,14,14]):M.column_dimensions[c].width=w
header(M,'Dashboard del mes','Elige el mes en la celda azul: todas las cifras y gráficos cambian solos.')
M.merge_cells('B5:H5');put(M,'B5','',font(8,True,MUTE),al=Alignment(vertical='center'))
put(M,'B6','MES ▼',font(9,True,MUTE),al=LEFT);M.merge_cells('C6:D6');put(M,'C6','Diciembre 2026',font(13,True,BLUE),LIGHT['blue'],CEN,br=B_ALL);M['D6'].fill=fill(LIGHT['blue'])
put(M,'E6','← elige el mes',font(8,False,MUTE,True),al=LEFT)
M.column_dimensions['P'].hidden=True
put(M,'P6','=IFERROR(INDEX(Listas!$B$2:$B$400,MATCH($C$6,Listas!$A$2:$A$400,0)),0)')
dv=DataValidation(type='list',formula1='=Listas!$A$2:$A$400',allow_blank=False);M.add_data_validation(dv);dv.add('C6')
K='$P$6'
put(M,'P8',f'=SUMIFS({MV},{MB},"Ingreso",{MK},{K})');put(M,'P9',f'=SUMIFS({MV},{MB},"Gasto",{MK},{K})');put(M,'P10',f'=SUMIFS({MV},{MB},"Deuda",{MK},{K})')
put(M,'P11',f'=SUMIFS({MV},{MB},"Ahorro",{MK},{K})-SUMIFS({MV},{MB},"Retiro",{MK},{K})')
card(M,2,8,'INGRESOS','=P8',GREEN,LIGHT['green'],caption='recibido')
card(M,4,8,'GASTOS','=P9',ORANGE,LIGHT['orange'],caption='gastado')
card(M,6,8,'A DEUDAS','=P10',PURPLE,LIGHT['purple'],caption='pagado a deudas')
card(M,8,8,'AHORRO','=P11',TEAL,LIGHT['teal'],caption='guardado en metas')
card(M,11,8,'TE QUEDÓ','=P8-P9-P10-P11',NAVY,LIGHT['navy'],caption='ingresos − todo lo demás')
# 50/30/20
band(M,'B12:H12','REGLA 50 / 30 / 20  ·  ¿cómo repartiste tus ingresos?',NAVY,sz=10)
th(M,13,'BCDEFGH',['GRUPO','IDEAL %','IDEAL $','REAL $','REAL %','DIFERENCIA','ESTADO'],'374151')
grp=[('Necesidades',0.5,'=SUMIF($C$24:$C$83,"Necesidades",$F$24:$F$83)',ORANGE),('Deseos',0.3,'=SUMIF($C$24:$C$83,"Deseos",$F$24:$F$83)',BLUE),('Ahorro y deudas',0.2,'=P10+P11+SUMIF($C$24:$C$83,"Ahorro",$F$24:$F$83)',TEAL)]
for i,(g,p,real,c) in enumerate(grp):
    r=14+i
    put(M,f'B{r}',g,font(10,True,c),al=LEFT,br=B_BOT);put(M,f'C{r}',p,font(10),nf='0%',al=CEN,br=B_BOT)
    put(M,f'D{r}',f'=$P$8*C{r}',font(10),nf=MONEY,br=B_BOT);put(M,f'E{r}',real,font(10,True),nf=MONEY,br=B_BOT)
    put(M,f'F{r}',f'=IF($P$8>0,E{r}/$P$8,0)',font(10,True,c),nf='0%',al=CEN,br=B_BOT)
    put(M,f'G{r}',f'=E{r}-D{r}',font(10),nf=MONEY,br=B_BOT)
    put(M,f'H{r}',(f'=IF($P$8=0,"—",IF(F{r}>=C{r},"✓ Bien","↑ Sube"))' if i==2 else f'=IF($P$8=0,"—",IF(F{r}<=C{r},"✓ Bien","⚠ Alto"))'),font(10,True),al=CEN,br=B_BOT)
M.conditional_formatting.add('H14:H16',FormulaRule(formula=['LEFT(H14,1)="✓"'],font=Font(name=F,bold=True,color=GREEN),fill=fill(LIGHT['green'])))
M.conditional_formatting.add('H14:H16',FormulaRule(formula=['OR(LEFT(H14,1)="⚠",LEFT(H14,1)="↑")'],font=Font(name=F,bold=True,color=RED),fill=fill(LIGHT['red'])))
put(M,'B18','Tip: en la hoja Presupuesto puedes cambiar el grupo de cada categoría (Necesidades / Deseos / Ahorro).',font(8,False,MUTE,True))
# tabla categorias (filas 24..83: la app escribe las filas reales)
band(M,'B22:I22','GASTO POR CATEGORÍA · presupuesto vs real',NAVY,sz=10)
th(M,23,'BCDEFGHI',['CATEGORÍA','GRUPO','TIPO','PRESUPUESTO','GASTADO','DISPONIBLE','% USADO','ESTADO'],'374151')
pattern(M,24,{'B':(None,LEFT,font(10,True)),'C':(None,CEN,font(9,c=MUTE)),'D':(None,CEN,font(9,c=MUTE)),'E':(MONEY,RIGHT,font(10)),'F':(MONEY,RIGHT,font(10,True)),'G':(MONEY,RIGHT,font(10)),'H':('0%',CEN,font(9)),'I':(None,CEN,font(9,True))})
M.conditional_formatting.add('H24:H83',DataBarRule(start_type='num',start_value=0,end_type='num',end_value=1,color=BLUE))
M.conditional_formatting.add('I24:I83',FormulaRule(formula=['LEFT(I24,1)="⚠"'],font=Font(name=F,bold=True,color=RED)))
M.conditional_formatting.add('I24:I83',FormulaRule(formula=['LEFT(I24,1)="✓"'],font=Font(name=F,bold=True,color=GREEN)))
M.conditional_formatting.add('G24:G83',FormulaRule(formula=['G24<0'],font=Font(name=F,bold=True,color=RED),fill=fill(LIGHT['red'])))
d2=DoughnutChart();d2.title='Tu 50/30/20 real';d2.height=7;d2.width=9.5;d2.holeSize=55
d2.add_data(Reference(M,min_col=5,min_row=14,max_row=16));d2.set_categories(Reference(M,min_col=2,min_row=14,max_row=16))
for i,c in enumerate([ORANGE,BLUE,TEAL]):
    pt=DataPoint(idx=i);pt.graphicalProperties.solidFill=c;d2.series[0].dPt.append(pt)
d2.dataLabels=DataLabelList();d2.dataLabels.showPercent=True;d2.dataLabels.showVal=False;d2.dataLabels.showCatName=False;d2.dataLabels.showSerName=False;d2.dataLabels.showLeaderLines=False
M.add_chart(d2,'K12')
bc=BarChart();bc.type='bar';bc.grouping='clustered';bc.title='Presupuesto vs gastado';bc.height=12;bc.width=13
bc.add_data(Reference(M,min_col=5,max_col=6,min_row=23,max_row=83),titles_from_data=True);bc.set_categories(Reference(M,min_col=2,min_row=24,max_row=83))
bc.series[0].graphicalProperties.solidFill='C7D2FE';bc.series[1].graphicalProperties.solidFill=ORANGE
for s in bc.series:s.graphicalProperties.line.noFill=True
bc.x_axis.scaling.orientation='maxMin';bc.y_axis.numFmt='"$"#,##0';bc.y_axis.majorGridlines=None;bc.gapWidth=60
M.add_chart(bc,'K28')

# ================= MOVIMIENTOS =================
V=sheet('Movimientos',tab=ORANGE)
for c,w in zip('ABCDEFG',[13,12,28,14,34,18,10]):V.column_dimensions[c].width=w
V.row_dimensions[1].height=30;V.merge_cells('A1:G1');put(V,'A1','MOVIMIENTOS',Font(name=F,size=16,bold=True,color=BLUE),al=Alignment(vertical='center',indent=1))
V.merge_cells('A2:G2');put(V,'A2','Agrega una fila por cada gasto, ingreso, pago de deuda o ahorro. Los dashboards se actualizan solos.',font(8,False,MUTE,True),al=Alignment(indent=1))
V.merge_cells('A3:G3');put(V,'A3','Tipo: Gasto · Ingreso · Deuda (pago) · Ahorro · Retiro (sacar de una meta)',font(8,False,MUTE),al=Alignment(indent=1))
th(V,4,'ABCDEFG',['FECHA','TIPO','CATEGORÍA / DEUDA / META','MONTO','NOTA','CÓMO ME SENTÍ','MES'])
for r,bf in [(5,None),(6,LIGHT['grey'])]:
    pattern(V,r,{'A':('dd/mm/yyyy',CEN,font(10)),'B':(None,CEN,font(10,True)),'C':(None,LEFT,font(10)),'D':(MONEY,RIGHT,font(10,True)),'E':(None,LEFT,font(9,c=MUTE)),'F':(None,CEN,font(9)),'G':('0',CEN,font(8,c='9CA3AF'))},bf)
V.freeze_panes='A5';V.auto_filter.ref='A4:G6'
for t,c,lf in [('Ingreso',GREEN,'green'),('Gasto',ORANGE,'orange'),('Deuda',PURPLE,'purple'),('Ahorro',TEAL,'teal'),('Retiro',TEAL,'teal')]:
    V.conditional_formatting.add('B5:B20000',FormulaRule(formula=[f'$B5="{t}"'],font=Font(name=F,bold=True,color=c),fill=fill(LIGHT[lf])))
    V.conditional_formatting.add('D5:D20000',FormulaRule(formula=[f'$B5="{t}"'],font=Font(name=F,bold=True,color=c)))
V.conditional_formatting.add('F5:F20000',FormulaRule(formula=['$F5="Me arrepiento"'],font=Font(name=F,bold=True,color=RED)))
dv=DataValidation(type='list',formula1='"Gasto,Ingreso,Deuda,Ahorro,Retiro"',allow_blank=True);V.add_data_validation(dv);dv.add('B5:B20000')
dv=DataValidation(type='list',formula1='"Necesario,Lo disfruté,Me arrepiento"',allow_blank=True);V.add_data_validation(dv);dv.add('F5:F20000')
dv=DataValidation(type='list',formula1='=Listas!$C$2:$C$400',allow_blank=True,showErrorMessage=False);V.add_data_validation(dv);dv.add('C5:C20000')

# ================= PRESUPUESTO =================
P=sheet('Presupuesto',tab=PURPLE)
for c,w in zip('BCDEFGHI',[24,12,15,3,26,12,15,15]):P.column_dimensions[c].width=w
header(P,'Presupuesto mensual','Edita los montos y el grupo 50/30/20 de cada categoría. Los dashboards usan estos valores.','I')
band(P,'B6:D6','INGRESOS DEL MES',GREEN,sz=10);th(P,7,'BCD',['INGRESO','TIPO','MONTO MENSUAL'],'374151')
band(P,'F6:I6','CATEGORÍAS DE GASTO',ORANGE,sz=10);th(P,7,'FGHI',['CATEGORÍA','TIPO','GRUPO 50/30/20','MONTO MENSUAL'],'374151')
put(P,'B5','Total ingresos',font(9,True,MUTE),al=LEFT);put(P,'D5','=SUM(D8:D27)',font(12,True,GREEN),nf=MONEY)
put(P,'F5','Total presupuesto',font(9,True,MUTE),al=LEFT);put(P,'I5','=SUM(I8:I107)',font(12,True,ORANGE),nf=MONEY)
put(P,'B29','Te sobra según el plan',font(9,True,MUTE),al=LEFT);put(P,'D29','=D5-I5-Deudas!$E$2',font(12,True,BLUE),LIGHT['blue'],CEN,MONEY);put(P,'B30','(ingresos − presupuesto − pagos mínimos de deudas)',font(8,False,MUTE,True))
pattern(P,8,{'B':(None,LEFT,font(10,True)),'C':(None,CEN,font(9,c=MUTE)),'D':(MONEY,RIGHT,font(10)),'F':(None,LEFT,font(10,True)),'G':(None,CEN,font(9,c=MUTE)),'H':(None,CEN,font(9,True)),'I':(MONEY,RIGHT,font(10))})
for t,c,lf in [('Necesidades',ORANGE,'orange'),('Deseos',BLUE,'blue'),('Ahorro',TEAL,'teal')]:
    P.conditional_formatting.add('H8:H107',FormulaRule(formula=[f'$H8="{t}"'],font=Font(name=F,bold=True,color=c),fill=fill(LIGHT[lf])))
dv=DataValidation(type='list',formula1='"Necesidades,Deseos,Ahorro"',allow_blank=True);P.add_data_validation(dv);dv.add('H8:H107')
dv=DataValidation(type='list',formula1='"Fijo,Variable"',allow_blank=True);P.add_data_validation(dv);dv.add('G8:G107');dv.add('C8:C27')

# ================= DEUDAS =================
D=sheet('Deudas',tab=PURPLE)
for c,w in zip('BCDEFGHIJK',[26,13,14,13,10,13,11,14,14,13]):D.column_dimensions[c].width=w
put(D,'B2','DEUDAS',Font(name=F,size=16,bold=True,color=PURPLE));put(D,'C2','Total que debes',font(9,True,MUTE),al=RIGHT)
put(D,'D2','=SUM(D5:D44)',Font(name=F,size=14,bold=True,color=PURPLE),LIGHT['purple'],CEN,MONEY)
put(D,'E2','=SUM(E5:E44)',font(11,True),LIGHT['grey'],CEN,MONEY);put(D,'F2','← mínimos al mes',font(8,False,MUTE,True))
put(D,'B3','El saldo baja cada vez que registras un pago (Tipo "Deuda") en Movimientos dentro de la app.',font(8,False,MUTE,True))
th(D,4,'BCDEFGHIJK',['DEUDA','TIPO','SALDO ACTUAL','PAGO MÍNIMO','TASA ANUAL','CUPO','% DEL CUPO','PAGADO (HISTORIAL)','SALDO INICIAL','AVANCE'],PURPLE)
pattern(D,5,{'B':(None,LEFT,font(10,True)),'C':(None,CEN,font(9,c=MUTE)),'D':(MONEY,RIGHT,font(10,True,PURPLE)),'E':(MONEY,RIGHT,font(10)),'F':('0.00"%"',CEN,font(10)),'G':(MONEY,RIGHT,font(10)),'H':('0%',CEN,font(10)),'I':(MONEY,RIGHT,font(10,c=GREEN)),'J':(MONEY,RIGHT,font(9,c=MUTE)),'K':('0%',CEN,font(10,True))})
D.conditional_formatting.add('K5:K44',DataBarRule(start_type='num',start_value=0,end_type='num',end_value=1,color=GREEN))
D.conditional_formatting.add('H5:H44',FormulaRule(formula=['AND(ISNUMBER(H5),H5>=0.7)'],font=Font(name=F,bold=True,color=RED),fill=fill(LIGHT['red'])))
db=BarChart();db.type='bar';db.title='Saldo por deuda';db.height=7;db.width=14
db.add_data(Reference(D,min_col=4,min_row=4,max_row=44),titles_from_data=True);db.set_categories(Reference(D,min_col=2,min_row=5,max_row=44))
db.series[0].graphicalProperties.solidFill=PURPLE;db.series[0].graphicalProperties.line.noFill=True;db.legend=None
db.x_axis.scaling.orientation='maxMin';db.y_axis.numFmt='"$"#,##0';db.y_axis.majorGridlines=None
D.add_chart(db,'M4')

# ================= METAS =================
T=sheet('Metas',tab=TEAL)
for c,w in zip('BCDEF',[28,15,15,15,14]):T.column_dimensions[c].width=w
put(T,'B2','METAS DE AHORRO',Font(name=F,size=16,bold=True,color=TEAL));put(T,'D3','ahorrado en total',font(8,False,MUTE,True),al=CEN)
put(T,'D2','=SUM(D5:D34)',Font(name=F,size=14,bold=True,color=TEAL),LIGHT['teal'],CEN,MONEY)
th(T,4,'BCDEF',['META','OBJETIVO','AHORRADO','FALTA','AVANCE'],TEAL)
pattern(T,5,{'B':(None,LEFT,font(10,True)),'C':(MONEY,RIGHT,font(10)),'D':(MONEY,RIGHT,font(10,True,TEAL)),'E':(MONEY,RIGHT,font(10)),'F':('0%',CEN,font(10,True))})
T.conditional_formatting.add('F5:F34',DataBarRule(start_type='num',start_value=0,end_type='num',end_value=1,color=TEAL))

# ================= LISTAS (oculta) =================
S=sheet('Listas');S['A1']='Mes';S['B1']='Clave';S['C1']='Categorías, deudas y metas'
S.sheet_state='hidden'

# ================= CÓMO USAR =================
H=sheet('Cómo usar',tab=NAVY)
H.column_dimensions['B'].width=100
put(H,'B2','Cómo usar tu Excel de Rumbo',Font(name=F,size=16,bold=True,color=BLUE))
tips=['1. Resumen: tu año completo. Cambia el año en la celda azul.','2. Mes: elige el mes en la celda azul y todo cambia: tarjetas, regla 50/30/20 y gráficos.',
'3. Movimientos: todo lo que registraste en la app. Puedes agregar filas aquí y se suman solas.','4. Presupuesto: tus ingresos y montos por categoría. Cambia el grupo 50/30/20 de cada categoría si quieres.',
'5. Deudas y Metas: saldos, avance y lo que llevas ahorrado en cada meta.','Regla 50/30/20: idealmente 50% de tus ingresos a necesidades, 30% a deseos y 20% a ahorro y pago de deudas.',
'Los colores: verde = ingresos · naranja = gastos · morado = deudas · verde azulado = ahorro.','Generado por la app Rumbo. Tus datos viven en la app; este archivo es una copia para revisar o compartir.']
for i,t in enumerate(tips):put(H,f'B{4+i*2}',t,font(10),al=Alignment(wrap_text=True,vertical='top'))

for ws in wb.worksheets:
    for ch in ws._charts:
        ch.roundedCorners=False
        if ch.legend is not None:ch.legend.overlay=False;ch.legend.position='b'
        if hasattr(ch,'x_axis'):
            try:ch.x_axis.delete=False;ch.y_axis.delete=False
            except Exception:pass
        if ch.title is not None:
            try:ch.title.overlay=False
            except Exception:pass
    ws.sheet_view.zoomScale=100
    ws.page_setup.orientation='landscape';ws.sheet_properties.pageSetUpPr.fitToPage=True;ws.page_setup.fitToWidth=1;ws.page_setup.fitToHeight=0
wb.active=0
import sys
wb.save(sys.argv[1] if len(sys.argv)>1 else 'rumbo-template.xlsx')
print('ok')
