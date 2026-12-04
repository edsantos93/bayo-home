const menu = document.querySelector('.menu-toggle');
const nav = document.querySelector('#navigation');
menu.addEventListener('click', () => {
  const open = menu.getAttribute('aria-expanded') !== 'true';
  menu.setAttribute('aria-expanded', String(open));
  menu.querySelector('.sr-only').textContent = open ? 'Fechar menu' : 'Abrir menu';
  nav.classList.toggle('open', open);
});
nav.querySelectorAll('a').forEach(a => a.addEventListener('click', () => {
  menu.setAttribute('aria-expanded', 'false'); nav.classList.remove('open');
}));
document.addEventListener('keydown', e => {
  if(e.key === 'Escape' && nav.classList.contains('open')) {
    menu.setAttribute('aria-expanded','false');nav.classList.remove('open');menu.focus();
  }
});

const dialog = document.querySelector('#budget-dialog');
const form = document.querySelector('#budget-form');
let dialogOpener;
document.querySelectorAll('[data-budget]').forEach(button => button.addEventListener('click', () => {
  dialogOpener = button;
  if(button.dataset.choice) form.elements.servico.value = button.dataset.choice;
  if(button.dataset.environment) form.elements.ambiente.value = button.dataset.environment;
  nav.classList.remove('open');menu.setAttribute('aria-expanded', 'false');
  dialog.showModal();
}));
document.querySelector('.dialog-close').addEventListener('click', () => dialog.close());
dialog.addEventListener('click', e => {if(e.target === dialog) {
  const r=dialog.getBoundingClientRect();
  if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom) dialog.close();
}});
dialog.addEventListener('close', () => dialogOpener?.focus());
form.addEventListener('submit', e => {
  e.preventDefault();
  const data = new FormData(form);
  const message=`Olá, Bayo! Gostaria de conversar sobre ${data.get('servico').toLowerCase()}. Ambiente: ${data.get('ambiente').toLowerCase()}. Vim pela proposta de nova home.`;
  window.open(`https://wa.me/5521978734797?text=${encodeURIComponent(message)}`, '_blank', 'noopener,noreferrer');
});

const descriptions = [
 ['PROTEÇÃO CONTÍNUA','Um olhar completo<br>para o seu ambiente.'],
 ['CUIDADO EM CADA DETALHE','Mais tranquilidade<br>na sua rotina.'],
 ['PREVENÇÃO E CONTROLE','Proteja o espaço<br>que você construiu.'],
 ['ATENÇÃO AO SEU PATRIMÔNIO','Cuidado que começa<br>onde você não vê.'],
 ['LIMPEZA DE RESERVATÓRIOS','Cuidar da água.<br>Cuidar do seu ambiente.'],
 ['EQUILÍBRIO NATURAL','Cada situação merece<br>um olhar atento.'],
 ['ORIENTAÇÃO PARA SEU NEGÓCIO','Uma rotina de cuidado<br>começa com orientação.']
];
document.querySelectorAll('[data-service]').forEach(button => button.addEventListener('click', () => {
  const wasOpen=button.getAttribute('aria-expanded')==='true';
  document.querySelectorAll('[data-service]').forEach(other => {
    const open = other === button && !wasOpen;
    other.setAttribute('aria-expanded',String(open));
    other.querySelector('span').textContent=open?'−':'+';
    other.closest('article').classList.toggle('active',open);
    document.getElementById(other.getAttribute('aria-controls')).hidden=!open;
  });
  if(!wasOpen){const [label,heading]=descriptions[Number(button.dataset.service)];
    document.querySelector('#service-label').textContent=label;
    document.querySelector('#service-highlight').innerHTML=heading;
  }
}));
