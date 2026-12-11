/* Ferramentas do Guia Expresso: calculadora de juros compostos e conversor de moedas. Sem bibliotecas. */
(function () {
  var brl = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' });
  function num(v) {
    v = String(v || '').replace(/[^\d,.-]/g, '');
    if (v.indexOf(',') > -1) v = v.replace(/\./g, '').replace(',', '.');  // 1.234,56
    else if (/^-?\d{1,3}(\.\d{3})+$/.test(v)) v = v.replace(/\./g, '');      // 10.000 (milhar)
    var n = parseFloat(v);
    return isFinite(n) ? n : 0;
  }
  function $(id) { return document.getElementById(id); }

  /* ---------- Juros compostos ---------- */
  var jc = $('jc-form');
  if (jc) {
    var calc = function () {
      var p = num($('jc-inicial').value), a = num($('jc-aporte').value), t = num($('jc-taxa').value) / 100;
      var anual = $('jc-taxa-tipo').value === 'ano', prazo = Math.round(num($('jc-prazo').value));
      var meses = $('jc-prazo-tipo').value === 'anos' ? prazo * 12 : prazo;
      if (meses < 1 || meses > 1200) { $('jc-res').hidden = true; return; }
      var i = anual ? Math.pow(1 + t, 1 / 12) - 1 : t;
      var saldo = p, investido = p, linhas = [], passo = meses > 36 ? 12 : 1;
      for (var m = 1; m <= meses; m++) {
        saldo = saldo * (1 + i) + a;
        investido += a;
        if (m % passo === 0 || m === meses) linhas.push([m, investido, saldo]);
      }
      var juros = saldo - investido;
      $('jc-total').textContent = brl.format(saldo);
      $('jc-investido').textContent = brl.format(investido);
      $('jc-juros').textContent = brl.format(juros);
      var pct = saldo > 0 ? Math.max(0, Math.min(100, investido / saldo * 100)) : 100;
      $('jc-barra-inv').style.width = pct.toFixed(1) + '%';
      $('jc-taxa-eq').textContent = anual
        ? 'Equivale a ' + (i * 100).toFixed(4).replace('.', ',') + '% ao mês.'
        : 'Equivale a ' + ((Math.pow(1 + i, 12) - 1) * 100).toFixed(2).replace('.', ',') + '% ao ano.';
      var h = '<tr><th>' + (passo === 12 ? 'Ano' : 'Mês') + '</th><th>Investido</th><th>Juros</th><th>Total</th></tr>';
      linhas.forEach(function (l) {
        var rot = passo === 12 ? (l[0] % 12 ? (l[0] / 12).toFixed(1).replace('.', ',') : l[0] / 12) : l[0];
        h += '<tr><td>' + rot + '</td><td>' + brl.format(l[1]) + '</td><td>' + brl.format(l[2] - l[1]) + '</td><td><strong>' + brl.format(l[2]) + '</strong></td></tr>';
      });
      $('jc-tabela').innerHTML = h;
      $('jc-res').hidden = false;
    };
    jc.addEventListener('input', calc);
    jc.addEventListener('change', calc);
    jc.addEventListener('submit', function (e) { e.preventDefault(); calc(); var r = $('jc-res'); if (r.scrollIntoView) r.scrollIntoView({ behavior: 'smooth', block: 'nearest' }); });
    calc();
  }

  /* ---------- Conversor de moedas ---------- */
  var cv = $('cv-form');
  if (cv) {
    var NOMES = { BRL: 'Real', USD: 'Dólar americano', EUR: 'Euro', GBP: 'Libra esterlina', CAD: 'Dólar canadense', AUD: 'Dólar australiano',
      CHF: 'Franco suíço', JPY: 'Iene japonês', DKK: 'Coroa dinamarquesa', NOK: 'Coroa norueguesa', SEK: 'Coroa sueca' };
    var IOF = 0.035, taxas = null, info = null;
    var fmt = function (v, m) {
      try { return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: m }).format(v); } catch (e) { return v.toFixed(2) + ' ' + m; }
    };
    var dataBr = function (s) { // "2026-12-10 13:04:28.946" ou ISO
      var m = String(s).match(/(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})/);
      return m ? m[3] + '/' + m[2] + '/' + m[1] + ' às ' + m[4] + 'h' + m[5] : s;
    };
    var conv = function () {
      if (!taxas) return;
      var v = num($('cv-valor').value), de = $('cv-de').value, para = $('cv-para').value;
      var rDe = de === 'BRL' ? 1 : (taxas[de] || {}).venda, rPara = para === 'BRL' ? 1 : (taxas[para] || {}).venda;
      if (!rDe || !rPara) { $('cv-resultado').textContent = 'Moeda sem cotação agora'; return; }
      var r = v * rDe / rPara;
      $('cv-resultado').textContent = fmt(r, para);
      $('cv-linha').textContent = fmt(v, de) + ' = ' + fmt(r, para) + ' · 1 ' + de + ' = ' + fmt(rDe / rPara, para);
      var iof = $('cv-iof');
      if (para === 'BRL' && de !== 'BRL') {
        iof.textContent = 'Pagando no cartão internacional, com IOF de 3,5%: cerca de ' + fmt(r * (1 + IOF), 'BRL') + ' (fora o spread do banco).';
        iof.hidden = false;
      } else if (de === 'BRL' && para !== 'BRL') {
        iof.textContent = 'Comprando moeda em espécie, o IOF de 3,5% reduz para cerca de ' + fmt(r / (1 + IOF), para) + ' (fora o spread da casa de câmbio).';
        iof.hidden = false;
      } else iof.hidden = true;
    };
    var montarTabela = function () {
      var h = '<tr><th>Moeda</th><th>Compra</th><th>Venda</th></tr>';
      Object.keys(NOMES).forEach(function (m) {
        if (m === 'BRL' || !taxas[m]) return;
        h += '<tr><td>' + NOMES[m] + ' (' + m + ')</td><td>' + fmt(taxas[m].compra, 'BRL') + '</td><td><strong>' + fmt(taxas[m].venda, 'BRL') + '</strong></td></tr>';
      });
      $('cv-tabela').innerHTML = h;
    };
    var pronto = function (t, fonte, quando) {
      taxas = t;
      $('cv-fonte').innerHTML = 'Cotação de referência: <strong>' + fonte + '</strong>, ' + quando + '. Bancos, cartões e casas de câmbio cobram spread e IOF, por isso o valor que você paga é maior.';
      $('cv-status').hidden = true;
      montarTabela();
      conv();
    };
    var erro = function () {
      $('cv-status').textContent = 'Não foi possível carregar a cotação agora. Tente de novo em alguns minutos.';
      $('cv-status').hidden = false;
      $('cv-resultado').textContent = 'Cotação indisponível';
    };
    var reserva = function () { // cotação comercial (AwesomeAPI), só se o Banco Central não responder
      var lista = Object.keys(NOMES).filter(function (m) { return m !== 'BRL'; });
      fetch('https://economia.awesomeapi.com.br/json/last/' + lista.map(function (m) { return m + '-BRL'; }).join(','))
        .then(function (r) { if (!r.ok) throw 0; return r.json(); })
        .then(function (j) {
          var t = {}, ult = '';
          lista.forEach(function (m) { var x = j[m + 'BRL']; if (x) { t[m] = { compra: +x.bid, venda: +x.ask }; ult = x.create_date; } });
          if (!Object.keys(t).length) throw 0;
          pronto(t, 'cotação comercial (AwesomeAPI)', 'atualizada em ' + dataBr(ult));
        })['catch'](erro);
    };
    var ptaxDireto = function () { // tenta a PTAX direto do Banco Central, a partir do navegador do leitor
      var d2 = function (x) { return ('0' + (x.getMonth() + 1)).slice(-2) + '-' + ('0' + x.getDate()).slice(-2) + '-' + x.getFullYear(); };
      var hoje = new Date(), ini = new Date(hoje.getTime() - 10 * 864e5);
      var lista = Object.keys(NOMES).filter(function (m) { return m !== 'BRL'; });
      Promise.all(lista.map(function (m) {
        return fetch('https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/CotacaoMoedaPeriodo(moeda=@moeda,dataInicial=@dataInicial,dataFinalCotacao=@dataFinalCotacao)' +
          "?@moeda='" + m + "'&@dataInicial='" + d2(ini) + "'&@dataFinalCotacao='" + d2(hoje) + "'&$format=json&$top=100")
          .then(function (r) { return r.ok ? r.json() : null; })
          .then(function (j) {
            var v = ((j && j.value) || []).reduce(function (a, b) { return !a || b.dataHoraCotacao > a.dataHoraCotacao ? b : a; }, null);
            return v ? [m, v] : null;
          })['catch'](function () { return null; });
      })).then(function (res) {
        var t = {}, usd = null;
        res.forEach(function (x) { if (x) { t[x[0]] = { compra: x[1].cotacaoCompra, venda: x[1].cotacaoVenda }; if (x[0] === 'USD' || !usd) usd = x[1]; } });
        if (usd) pronto(t, 'PTAX do Banco Central', 'boletim ' + String(usd.tipoBoletim || '').toLowerCase() + ' de ' + dataBr(usd.dataHoraCotacao));
      });
    };
    fetch('/api/cotacoes')
      .then(function (r) { if (!r.ok) throw 0; return r.json(); })
      .then(function (j) {
        var t = {}, ult = null;
        Object.keys(j.moedas || {}).forEach(function (m) {
          var x = j.moedas[m]; t[m] = { compra: x.compra, venda: x.venda };
          if (m === 'USD' || !ult) ult = x;
        });
        if (!Object.keys(t).length) throw 0;
        if (/europeu/i.test(j.fonte || '')) {
          pronto(t, 'taxa de referência do Banco Central Europeu', 'de ' + dataBr(ult.dataHora).replace(/ às.*/, ''));
          ptaxDireto();
        }
        else pronto(t, 'PTAX do Banco Central', 'boletim ' + String(ult.boletim || '').toLowerCase() + ' de ' + dataBr(ult.dataHora));
      })['catch'](reserva);
    cv.addEventListener('input', conv);
    cv.addEventListener('change', conv);
    cv.addEventListener('submit', function (e) { e.preventDefault(); conv(); });
    $('cv-inverter').addEventListener('click', function () {
      var a = $('cv-de').value; $('cv-de').value = $('cv-para').value; $('cv-para').value = a; conv();
    });
  }
})();
