// Biểu đồ đã có sẵn trong HTML. Tệp này chỉ thêm phần bấm chọn tháng và đổi tiêu chuẩn.
(() => {
  const du = JSON.parse(document.getElementById('so-lieu').textContent);
  const cot = [...document.querySelectorAll('.cot')];
  const docSo = document.querySelector('.doc-so');
  const boChon = document.querySelector('.bo-chon');
  const muc = {mua: '1', gio: '20', song: '1.25'};
  let thang = 5;                       // đếm từ 0, nên 5 là tháng 6
  const pt = n => Math.round(n) + '%';

  function ve() {
    const dep = du.dep[`${muc.mua}|${muc.gio}|${muc.song}`];
    const cao = Math.max(...dep);
    cot.forEach((el, i) => {
      el.style.setProperty('--p', dep[i]);
      el.querySelector('b').textContent = pt(dep[i]);
      // Tô vàng các tháng kém tháng đẹp nhất không quá 10 điểm.
      el.classList.toggle('tot', cao - dep[i] <= 10);
      el.setAttribute('aria-pressed', String(i === thang));
      el.setAttribute('aria-label', `Tháng ${i + 1}: ${pt(dep[i])} số ngày đẹp`);
    });
    const o = docSo.querySelectorAll('strong');
    docSo.querySelector('b').textContent = `Tháng ${thang + 1}`;
    o[0].textContent = `${Math.round(dep[thang] * du.so_ngay[thang] / 100)} ngày`;
    o[1].textContent = pt(du.mua[muc.mua][thang]);
    o[2].textContent = pt(du.gio[muc.gio][thang]);
    o[3].textContent = pt(du.song[muc.song][thang]);
    boChon.querySelectorAll('button').forEach(nut =>
      nut.setAttribute('aria-pressed', String(muc[nut.parentElement.dataset.loc] === nut.dataset.v)));
  }

  cot.forEach((el, i) => {
    const chon = () => { thang = i; ve(); };
    el.addEventListener('click', chon);
    el.addEventListener('focus', chon);
    el.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') chon(); });
  });
  boChon.addEventListener('click', e => {
    const nut = e.target.closest('button');
    if (!nut) return;
    muc[nut.parentElement.dataset.loc] = nut.dataset.v;
    ve();
  });
  boChon.hidden = false;
  ve();
})();
