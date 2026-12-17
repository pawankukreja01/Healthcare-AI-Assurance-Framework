"""Render a reviewer brief and technical appendix from computed evidence."""
import csv
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit

NAVY, TEAL, SLATE = "#103442", "#006957", "#344F5C"


def render(root, r, c):
    pdf = canvas.Canvas(str(root/"Review.pdf"), pagesize=(595,842))
    pdf.setTitle("Healthcare AI assurance | Review and evidence")
    def text(x,y,s,size=11,bold=False,col=NAVY):
        pdf.setFillColor(col)
        pdf.setFont("Helvetica-Bold" if bold else "Helvetica",size)
        pdf.drawString(x,842-y,str(s))
    def start(n,title,sub):
        text(38,40,"HEALTHCARE AI ASSURANCE     /     MODEL REVIEW",10,True,TEAL)
        text(507,40,f"0{n} / 03",10,True,TEAL)
        text(38,86,title,24,True)
        text(38,111,sub,11,False,SLATE)
        pdf.setStrokeColor(TEAL)
        pdf.line(38,710,557,710)
        pdf.line(38,53,557,53)
        text(38,809,"EDUCATIONAL BENCHMARK     /     OFFLINE ONLY",9,True,TEAL)
        text(385,809,"Evidence and code in project archive",9,False,SLATE)
    def para(y,title,s):
        text(38,y,title,14,True,TEAL)
        for i,line in enumerate(simpleSplit(s,"Helvetica",11,514)):
            text(38,y+22+16*i,line,11,False,SLATE)
    def table(y,pos,rows):
        for i,row in enumerate(rows):
            yy=y+i*24
            if i%2==0:
                pdf.setFillColor("#E7F3F0")
                pdf.rect(38,842-yy-7,519,24,fill=1,stroke=0)
            for x,cell in zip(pos,row):
                text(x,yy,cell,10,i==0)
    s=r["stress"]["Serum panel unavailable"]
    base=r["clean"]["mae"]
    z=r["review"][4]
    a=c["Logistic regression"]["thresholds"]
    runs=list(csv.DictReader((root/"sensitivity.csv").open()))
    count=sum(float(row['serum_delta'])>0 for row in runs)
    start(1,"When should a model defer?","Decision brief   /   Missing laboratory results and classification errors")
    para(164,"Recommendation: keep both models offline",
         "A research team can use these tests to identify failure modes. Neither benchmark establishes whether errors are acceptable in a real workflow. Define tolerances and review capacity before testing a new use.")
    para(274,"A missing laboratory panel changes prediction error",
         f"On 111 held-out diabetes records, replacing all six serum measurements with training medians raised mean absolute error from {base:.2f} to {s['mae']:.2f} points ({s['delta_mae']/base:.1%}). Error rose in {count} of {len(runs)} additional overlapping splits. This measures a simulated failure, not its frequency in practice.")
    para(382,"Manual review can move the burden onto one group",
         f"With a simulated 25% outage, the rule withheld {z['reviewed']} of 111 predictions. When missing results were deliberately concentrated among people aged 50+, {z['rates']['age 50+']:.1%} of that group required review versus zero under 50. Review does not improve predictions on unchanged records. Its value depends on how quickly missing data can be recovered.")
    para(506,"Thresholds change which mistakes a classifier makes",
         f"On 143 held-out breast tumour samples, lowering the logistic regression threshold from 0.50 to 0.30 reduced missed malignant labels from {a[9]['fn']} to {a[5]['fn']}, with {a[5]['fp']} false positive at both settings. Selecting a threshold after seeing these results would require a fresh evaluation.")
    para(616,"What a reviewer should request next",
         "1. Define the intended decision, acceptable errors and delay limits with domain specialists.\n2. Test the review process with realistic missingness and measure workload by group.\n3. Freeze the model, thresholds and protocol before evaluation on independent data.")
    text(38,751,"Sources: scikit-learn diabetes and UCI Wisconsin Diagnostic Breast Cancer benchmarks.",10,False,SLATE)
    pdf.showPage()
    start(2,"How reliable is the progression score?","Regression   /   Diabetes benchmark   /   248 training, 83 calibration and 111 test records")
    table(165,[46,225,298,432],[["Scenario","MAE","95% CI for change","Coverage"]]+
          [[k,f"{v['mae']:.2f}", "Reference" if k=="Complete" else " to ".join(f"{x:.2f}" for x in v["delta_ci95"]),f"{v['coverage']:.1%}"] for k,v in {"Complete":r["clean"], **r["stress"]}.items()])
    para(302,"What the uncertainty measures mean",
         f"Ridge regression beat the training median baseline (MAE {r['baseline_mae']:.2f}). Paired 95% bootstrap intervals use 5,000 resamples of test rows. The separate 90% conformal prediction interval extends {r['half_width']:.1f} points either side of each prediction. That width may limit its usefulness. Coverage can deteriorate under a data shift.")
    table(412,[46,226,298,432],[["Group","Count","MAE","Coverage"]]+
          [[k,v["n"],f"{v['mae']:.2f}",f"{v['coverage']:.1%}"] for k,v in r["groups"].items()])
    gap=r['sex_gap_1_minus_2']
    para(550,"Group differences remain unresolved",
         f"The sex-code MAE gap was {gap['difference']:.2f} points (95% interval {gap['ci95'][0]:.2f} to {gap['ci95'][1]:.2f}). It changed direction across splits. The evidence cannot establish equal performance. Codes are shown as provided. Age 50 is an illustrative boundary.")
    para(658,"What influences predictions?",
         "Mean absolute linear SHAP contributions were largest for serum features s1 and s5 and BMI. The calculation uses the training distribution as a background. Correlated features can carry overlapping information. A large contribution does not establish a causal effect.")
    pdf.showPage()
    start(3,"Which errors does the threshold hide?","Classification   /   Wisconsin diagnostic benchmark   /   426 training and 143 test samples")
    table(164,[46,193,270,339,409,473],[["Model","ROC AUC","AP","Brier","Misses","False alarms"]]+
          [[k,f"{v['roc_auc']:.3f}",f"{v['average_precision']:.3f}",f"{v['brier']:.3f}",v['thresholds'][9]['fn'],v['thresholds'][9]['fp']] for k,v in c.items()])
    para(354,"Comparing models at a fixed threshold of 0.50",
         "Malignant is the positive label. ROC AUC measures ranking and average precision (AP) summarises the precision-recall trade-off. Lower Brier scores indicate less squared probability error. The small holdout cannot establish a definitive winner.")
    table(453,[46,162,264,357,438],[["Logistic cutoff","Sensitivity","Specificity","Misses","False alarms"]]+
          [[f"{v['threshold']:.2f}",f"{v['sensitivity']:.1%}",f"{v['specificity']:.1%}",v['fn'],v['fp']] for v in a[5:14:4]])
    para(580,"Stress test and limits",
         "A single noise simulation added Gaussian perturbations of 0.25 standard deviations to each scaled input. It tests sensitivity to a hypothetical error pattern. No measurement process was validated. This dataset lacks demographic fields suitable for a demographic fairness audit.")
    para(690,"Reproduce the assessment",
         "Run python run.py for the core benchmark. Dashboard.html contains the threshold sweep, calibration bins and outage controls. See evidence.json for full metrics, sensitivity.csv for repeated splits and GOVERNANCE.md for risk controls.")
    pdf.save()
