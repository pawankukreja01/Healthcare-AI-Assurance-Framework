// Exercise the generated script with mock controls. No browser or network required.
const fs=require("fs"), vm=require("vm"), assert=require("assert");
const html=fs.readFileSync("Dashboard.html","utf8");
const elements=Object.fromEntries([...html.matchAll(/ id="([^"]+)"/g)].map(m=>[m[1],{}]));
const ctx={document:{getElementById:id=>elements[id]}};
elements.model.value="Logistic regression";
elements.cut.value="9";
elements.pattern.value="Random";
elements.pct.value="25%";
vm.runInNewContext(html.split("<script>")[1].split("</script>")[0],ctx);
const data=JSON.parse(fs.readFileSync("evidence.json","utf8"));
let count=0;
for(const [model,entry] of Object.entries(data.classification)){
 for(const [i,t] of entry.thresholds.entries()){
  for (const r of data.diabetes.review){
    elements.cut.value=i;
    elements.model.value=model;
    elements.pct.value=r.pct+"%";
    elements.pattern.value=r.pattern;
    elements.cut.oninput();
    assert(elements.counts.innerHTML.includes("Missed positives<b>"+t.fn+"</b>"));
    assert(elements.work.innerHTML.includes("Sent for review<b>"+r.reviewed+"</b>"));
    assert(!elements.counts.innerHTML.includes("NaN"));
    count++;
  }
 }
}
console.log(count+" simulated control combinations passed");
