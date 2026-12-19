// Small stroke icons share a 24-unit grid.
const paths={
 plus:'M12 5v14 M5 12h14',
 minus:'M5 12h14',
 search:'M17 10.5a6.5 6.5 0 1 1-13 0 6.5 6.5 0 1 1 13 0 M15.1 15.1 21 21',
 layers:'M12 2 2 7.25 12 12.5 22 7.25 12 2Z M2 11.9 12 17.2 22 11.9 M2 16.5 12 21.8 22 16.5',
 sun:'M16.4 12a4.4 4.4 0 1 1-8.8 0 4.4 4.4 0 1 1 8.8 0M12 2V4.5 M12 19.5V22 M2 12H4.5 M19.5 12H22 M4.93 4.93 6.7 6.7 M17.3 17.3 19.07 19.07 M4.93 19.07 6.7 17.3 M17.3 6.7 19.07 4.93',
 walk:'M14.8 4a1.8 1.8 0 1 0-3.6 0 1.8 1.8 0 0 0 3.6 0 M6 13l1.4-4 4.6-2 3.5 4 3.5 1 M12 7l-1.8 6.2L15 16l1.5 5.3 M10.3 13 9 17.3 5 21',
 home:'M2.5 11.5 12 3l9.5 8.5 M5 10v10h5v-6h4v6h5V10',
 rule:'M2 15 15 2l7 7L9 22 2 15Z M6 11l3 3 M9 8l2 2 M12 5l3 3',
 map:'M3 5 9 3l6 2.5 6-2v15l-6 2-6-2.5-6 2V5Z M9 3v15 M15 5.5v15',
 camera:'M8.5 6 10 3.5h4L15.5 6H20a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2Z M16.1 12.7a4.1 4.1 0 1 1-8.2 0 4.1 4.1 0 1 1 8.2 0',
 full:'M3 9V3h6 M15 3h6v6 M21 15v6h-6 M9 21H3v-6',
 help:'M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M9.1 9a3 3 0 0 1 3-2.5c3.1 0 3.8 3.2 1.9 4.9-1.5 1.25-2 1.35-2 2.6 M12 17.3v.1',
 info:'M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 10.5v6.2 M12 7.2v.3',
 more:'M5 12v.1 M12 12v.1 M19 12v.1',
 left:'M14.5 5 7.5 12l7 7',right:'M9.5 5l7 7-7 7',up:'M5 15l7-7 7 7',down:'M5 9l7 7 7-7',
 expand:'M13 3h8v8 M21 3l-8 8 M3 13v8h8 M3 21l8-8',
 play:'M7.4 4.4 20 12 7.4 19.6Z',
 pause:'M7 5h3v14H7Z M14 5h3v14h-3Z',
 close:'M5 5l14 14 M19 5 5 19',
 eye:'M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12Z M15.2 12a3.2 3.2 0 1 1-6.4 0 3.2 3.2 0 1 1 6.4 0',
 focus:'M19.5 12a7.5 7.5 0 1 1-15 0 7.5 7.5 0 1 1 15 0 M12 2v5 M12 17v5 M2 12h5 M17 12h5',
 orbit:'M6 16c-5 0-5-5 1-9s14-4 15-.2c1 4.8-8 11-16 10 M8 13 5 17l4 3 M16 12a4 4 0 1 1-8 0 4 4 0 1 1 8 0',
 above:'M3 8V3h5 M16 3h5v5 M21 16v5h-5 M8 21H3v-5 M8 8h8v8H8z',
 gallery:'M3 5h18v14H3z M3 16l6-6 4 4 2-2 6 5 M15 9h.2',
 pin:'M19 9.5c0 5-7 12-7 12s-7-7-7-12a7 7 0 1 1 14 0Z M14.4 9.5a2.4 2.4 0 1 1-4.8 0 2.4 2.4 0 1 1 4.8 0'
};
export function icon(k){
 const solid=['play','pause'].includes(k);
 return '<svg class="icon" viewBox="0 0 24 24" fill="'+(solid?'currentColor':'none')+'" stroke="currentColor" stroke-width="'+(k==='more'?3.7:1.75)+'" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+paths[k]+'"/></svg>';
}
export function setIcon(el,k,title){
 el.innerHTML=icon(k);
 if(title)el.title=title;
 if(el.title)el.setAttribute('aria-label',el.title);
}
export function icons(){
 document.querySelectorAll('[data-icon]').forEach(el=>setIcon(el,el.dataset.icon))
}
