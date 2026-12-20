"""Generate synthetic portfolio risk reports with auditable scoring."""
import argparse
from pathlib import Path
from collections import Counter
from model import seed,load,summarize,PD
from reporting import *
ROOT=Path(__file__).resolve().parent
def run(path,out,lgd=.45):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    rows=load(path,lgd);s=summarize(rows);band=list(PD);cols=[TEAL,GOLD,RED]
    m=[("Portfolio loans",s["loans"],"Fictional exposures"),("Total exposure",f'₹{s["exposure_inr"]/1e6:.1f}m',"Exposure at default"),
       ("Estimated loss",f'₹{s["expected_loss_inr"]/1e6:.2f}m',f'{s["expected_loss_rate"]:.1%} of exposure'),
       ("High-risk loans",s["bands"]["High"]["count"],"Score ≥ 55 / 100")]
    subtitle=f"Rule-based portfolio monitoring  |  Illustrative LGD {lgd:.0%}  |  Synthetic loans"
    fig=page("Credit risk assessment",subtitle,m)
    ax=panel(fig,[.075,.17,.39,.43],"Portfolio breakdown","Number of loans")
    count=[s["bands"][b]["count"] for b in band];ax.bar(band,count,color=cols,width=.58);ax.set_ylim(0,max(count)*1.25)
    for i,v in enumerate(count):ax.text(i,v+max(count)*.03,str(v),ha="center",weight="bold")
    ax=panel(fig,[.55,.17,.38,.43],"Estimated loss by risk band","INR lakh")
    loss=[s["bands"][b]["expected_loss_inr"]/100000 for b in band];ax.bar(band,loss,color=cols,width=.58);ax.set_ylim(0,max(1,max(loss)*1.25))
    for i,v in enumerate(loss):ax.text(i,v+max(loss)*.03,f"{v:.1f}",ha="center",weight="bold")
    save(fig,out/"dashboard.png")
    fig=page("Risk review queue",subtitle,[("Low risk",count[0],"0–24 points"),("Moderate risk",count[1],"25–54 points"),("High risk",count[2],"55–100 points")])
    ax=fig.add_axes([.06,.18,.50,.43]);ax.axis("off");ax.set_title("Highest-loss synthetic records",loc="left",pad=13)
    top=sorted(rows,key=lambda r:(r["expected_loss_inr"],r["score"]),reverse=True)[:8]
    table=ax.table(cellText=[[r["loan_id"],r["band"],str(r["score"]),f'₹{r["expected_loss_inr"]:,.0f}',r["primary_driver"]] for r in top],
                   colLabels=["ID","Band","Score","Est. loss","Top driver"],cellLoc="left",loc="upper left",colWidths=[.16,.18,.13,.22,.31],bbox=[0,0,1,.95])
    table.auto_set_font_size(False);table.set_fontsize(9)
    for (i,j),cell in table.get_celld().items():
        cell.set_edgecolor(GRID);cell.set_facecolor("#e2edf4" if i==0 else "white" if i%2 else "#f8fafc")
        if i==0:cell.set_text_props(weight="bold")
    ax=panel(fig,[.70,.18,.23,.43],"Primary risk drivers","")
    c=Counter(r["primary_driver"] for r in rows)
    labels=sorted(c,key=c.get);ax.barh(labels,[c[k] for k in labels],color=BLUE)
    ax.grid(axis="y",visible=False);ax.grid(axis="x",color=GRID);ax.set_xlabel("Loans");ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    save(fig,out/"risk-review.png")
    csv_file(out/"scored_loans.csv",[{k:round(v,4) if isinstance(v,float) else v for k,v in r.items()} for r in rows])
    json_file(out/"summary.json",s)
    html_report(out,"Credit risk assessment",subtitle,m,[("Portfolio overview","dashboard.png"),("Explainable review queue","risk-review.png")],["scored_loans.csv","summary.json"],"A transparent teaching score; PD values and LGD are assumed. This is not a validated lending model and must not be used for credit decisions.")
    return s
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--input",type=Path,default=ROOT/"data/loans.csv");p.add_argument("--out",type=Path,default=ROOT/"output");p.add_argument("--lgd",type=float,default=.45);p.add_argument("--generate",action="store_true",help="Replace input with deterministic synthetic data")
    x=p.parse_args()
    if x.generate:seed(x.input)
    s=run(x.input,x.out,x.lgd);print(f"{s['loans']} fictional loans scored; estimated loss {s['expected_loss_inr']:.2f} INR. Reports: {x.out}")
