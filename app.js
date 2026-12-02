const money=n=>new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0}).format(n);
async function loadSummary(){
 const res=await fetch('/api/summary'); const d=await res.json();
 document.getElementById('totalEmployees').textContent=d.total_employees.toLocaleString('en-IN');
 document.getElementById('avgComp').textContent=money(d.average_compensation);
 document.getElementById('avgCompMonthly').textContent='Monthly average: '+money(d.average_monthly_compensation);
 document.getElementById('r2').textContent=(d.metrics.r2*100).toFixed(1)+'%';
 document.getElementById('mae').textContent=money(d.metrics.mae);
 const ctx=document.getElementById('roleChart');
 new Chart(ctx,{type:'bar',data:{labels:d.role_labels,datasets:[{data:d.role_values,backgroundColor:'#8174e9',borderRadius:5,maxBarThickness:26}]},options:{responsive:true,maintainAspectRatio:false,indexAxis:'y',plugins:{legend:{display:false},tooltip:{callbacks:{label:c=>money(c.raw)}}},scales:{x:{grid:{color:'#f0f0f5'},ticks:{font:{size:9},callback:v=>(v/100000).toFixed(0)+'L'}},y:{grid:{display:false},ticks:{font:{size:9}}}}}});
}
async function loadHistory(){
 const body=document.getElementById('historyBody'); const res=await fetch('/api/history'); const rows=await res.json();
 if(!rows.length){body.innerHTML='<tr><td colspan="5" class="empty">No predictions yet. Run a prediction to get started.</td></tr>';return;}
 body.innerHTML=rows.map(r=>`<tr><td>${r.job_role}</td><td>${r.experience_years} years</td><td>${r.location}</td><td>${money(Number(r.prediction))}</td><td>${money(Number(r.prediction)/12)}</td><td>${r.created_at}</td></tr>`).join('');
}
document.getElementById('predictForm').addEventListener('submit',async e=>{
 e.preventDefault();const btn=document.getElementById('predictBtn');btn.disabled=true;btn.textContent='Analyzing employee profile…';
 const payload={};['age','experience_years','education','job_role','location','performance_rating','skills_count'].forEach(k=>payload[k]=document.getElementById(k).value);
 ['age','experience_years','performance_rating','skills_count'].forEach(k=>payload[k]=Number(payload[k]));
 try{
  const res=await fetch('/predict',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});const d=await res.json();
  if(!res.ok)throw new Error(d.error||'Prediction failed');
  document.getElementById('predictionValue').textContent=money(d.prediction);
  document.getElementById('predictionMonthly').textContent=money(d.monthly_prediction);
  document.getElementById('resultDescription').textContent=`Estimated for ${payload.job_role} with ${payload.experience_years} years of experience in ${payload.location}.`;
  document.getElementById('resultBox').classList.remove('hidden');
  await fetch('/api/history',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({...payload,prediction:d.prediction,monthly_prediction:d.monthly_prediction})});
  await loadHistory();
 }catch(err){alert(err.message)}
 finally{btn.disabled=false;btn.innerHTML='<span>✦</span> Generate salary prediction <span class="arrow">→</span>'}
});
document.getElementById('refreshHistory').addEventListener('click',loadHistory);
loadSummary().catch(()=>{});loadHistory().catch(()=>{});
