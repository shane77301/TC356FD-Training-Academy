function addReportControls(container, name, rows) {
  const print = document.createElement('button')
  print.textContent = 'Print individual training record'
  print.onclick = () => {
    const frame = document.createElement('iframe')
    frame.style.cssText='position:fixed;width:1px;height:1px;bottom:0;border:0'
    document.body.append(frame)
    const doc=frame.contentDocument
    doc.body.innerHTML = '<style>body{font:12px system-ui}table{width:100%;border-collapse:collapse}td,th{border:1px solid #888;padding:4px;text-align:left;overflow-wrap:anywhere}tr{break-inside:avoid}</style><h1>TC356 · Training record</h1><h2></h2><p>Department use only. Confirm official requirements and supporting documents separately. This record does not grant certification.</p><table><thead></thead><tbody></tbody></table>'
    doc.querySelector('h2').textContent=name+' · '+new Date().toLocaleDateString()
    rows.forEach((row,i)=>{
      const tr=doc.querySelector(i?'tbody':'thead').insertRow()
      for(let j=1;j<7;j++) tr.insertCell().textContent=row[j]??''
    })
    frame.contentWindow.onafterprint=()=>setTimeout(()=>frame.remove(),0)
    frame.contentWindow.print()
  }
  const download=document.createElement('button')
  download.textContent='Export individual record · CSV'
  download.onclick=()=>{
    const escapeCell=value=>{
      let text=String(value??'')
      if(/^\s*[=+@-]/.test(text))text="'"+text
      return '"'+text.replaceAll('"','""')+'"'
    }
    const csv=rows.map(r=>Array.from({length:7},(_,i)=>escapeCell(r[i])).join(',')).join('\r\n')
    const a=document.createElement('a')
    a.href=URL.createObjectURL(new Blob(['\uFEFF'+csv],{type:'text/csv;charset=utf-8'}))
    a.download='TC356-training-record.csv'
    a.click()
    setTimeout(()=>URL.revokeObjectURL(a.href),30000)
  }
  container.append(print,download)
}
