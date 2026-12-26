/* Ferramentas do Guia Expresso: juros compostos, saque-aniversário, abono PIS, rescisão e conversor de moedas. Sem bibliotecas. */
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

  function linhas(id, cab, dados) {
    $(id).innerHTML = '<tr>' + cab.map(function (c) { return '<th>' + c + '</th>'; }).join('') + '</tr>' +
      dados.map(function (l) { return '<tr>' + l.map(function (c) { return '<td>' + c + '</td>'; }).join('') + '</tr>'; }).join('');
  }
  function ligar(form, calc) {
    form.addEventListener('input', calc);
    form.addEventListener('change', calc);
    form.addEventListener('submit', function (e) { e.preventDefault(); calc(); });
    calc();
  }

  /* ---------- Saque-aniversário (Lei 13.932/2019, anexo) ---------- */
  var FAIXAS = [[500, 0.5, 0], [1000, 0.4, 50], [5000, 0.3, 150], [10000, 0.2, 650], [15000, 0.15, 1150], [20000, 0.1, 1900], [Infinity, 0.05, 2900]];
  function saqueAniversario(saldo) {
    var f = FAIXAS.filter(function (x) { return saldo <= x[0]; })[0];
    return { valor: Math.min(saldo, saldo * f[1] + f[2]), aliquota: f[1], parcela: f[2] };
  }
  var sa = $('sa-form');
  if (sa) ligar(sa, function () {
    var total = Math.max(0, num($('sa-total').value)), atual = Math.min(total, Math.max(0, num($('sa-atual').value))), sal = Math.max(0, num($('sa-salario').value));
    $('sa-res').hidden = !total;
    if (!total) return;
    var s = saqueAniversario(total), multa = atual * 0.4;
    $('sa-saque').textContent = brl.format(s.valor);
    $('sa-conta').textContent = Math.round(s.aliquota * 100) + '% de ' + brl.format(total) + (s.parcela ? ' + ' + brl.format(s.parcela) : '') + '. Continuam no FGTS ' + brl.format(total - s.valor) + '.';
    linhas('sa-demissao', ['Se fosse demitido hoje', 'Saque-rescisão', 'Saque-aniversário'], [
      ['Multa de 40%', brl.format(multa), brl.format(multa)],
      ['Saldo do emprego atual', brl.format(atual), 'fica retido'],
      ['<strong>Total na demissão</strong>', '<strong>' + brl.format(atual + multa) + '</strong>', '<strong>' + brl.format(multa) + '</strong>']
    ]);
    $('sa-dif').textContent = 'No saque-aniversário, ' + brl.format(atual) + ' deixariam de cair na sua mão na demissão.';
    var saldo = total, acum = 0, anos = [];
    for (var a = 1; a <= 5; a++) {
      var q = saqueAniversario(saldo).valor;
      acum += q;
      saldo = (saldo - q) * 1.03 + sal * 0.08 * (13 + 1 / 3);
      anos.push([a, brl.format(q), brl.format(acum), brl.format(saldo)]);
    }
    linhas('sa-anos', ['Ano', 'Saque', 'Total sacado', 'Saldo no fim do ano'], anos);
  });

  /* ---------- Abono PIS/Pasep 2027 (ano-base 2025) ---------- */
  var ap = $('ap-form');
  if (ap) ligar(ap, function () {
    var MINIMO = 1743, TETO = 2873.87;
    var DATAS = ['15/02/2027', '15/03/2027', '15/04/2027', '15/04/2027', '17/05/2027', '17/05/2027', '15/06/2027', '15/06/2027', '15/07/2027', '15/07/2027', '16/08/2027', '16/08/2027'];
    var meses = +$('ap-meses').value, media = num($('ap-media').value), motivos = [];
    if ($('ap-empregador').value === 'pf') motivos.push('Trabalho para pessoa física, como o doméstico, não dá direito ao abono.');
    if ($('ap-empregador').value === 'mei') motivos.push('MEI e autônomo não recebem abono pelo próprio trabalho.');
    if (!meses) motivos.push('É preciso ter trabalhado pelo menos 30 dias com carteira em 2025.');
    if (media > TETO) motivos.push('A média passou do limite estimado de ' + brl.format(TETO) + ' por mês.');
    if ($('ap-cinco').value === 'nao') motivos.push('É preciso estar inscrito no PIS/Pasep há pelo menos 5 anos.');
    var ok = !motivos.length;
    $('ap-rotulo').textContent = ok ? 'Pelas regras, você deve receber' : 'Pelas regras, você não deve receber';
    $('ap-valor').textContent = ok ? brl.format(Math.ceil(MINIMO * meses / 12)) : brl.format(0);
    $('ap-data').textContent = ok ? 'Pagamento a partir de ' + DATAS[+$('ap-mes').value - 1] + '. Consulta no app a partir de 05/02/2027.' : '';
    $('ap-motivos').innerHTML = motivos.map(function (m) { return '<li>' + m + '</li>'; }).join('');
    $('ap-res').hidden = false;
  });

  /* ---------- Rescisão (contrato por prazo indeterminado, valores brutos) ---------- */
  var DIA = 864e5;
  function data(v) { var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(v || ''); return m ? new Date(Date.UTC(+m[1], m[2] - 1, +m[3])) : null; }
  function somaDias(d, n) { return new Date(d.getTime() + n * DIA); }
  function somaMeses(d, n) { // mesmo dia n meses depois; se não existir, o último dia do mês
    var alvo = new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth() + n, 1));
    var ultimo = new Date(Date.UTC(alvo.getUTCFullYear(), alvo.getUTCMonth() + 1, 0)).getUTCDate();
    alvo.setUTCDate(Math.min(d.getUTCDate(), ultimo));
    return alvo;
  }
  function br(d) { return ('0' + d.getUTCDate()).slice(-2) + '/' + ('0' + (d.getUTCMonth() + 1)).slice(-2) + '/' + d.getUTCFullYear(); }
  function avosAniversario(ini, fim) { // períodos mensais contados de ini; fração de 15 dias ou mais vale um mês
    var n = 0;
    while (somaDias(somaMeses(ini, n + 1), -1) <= fim) n++;
    var resto = Math.round((fim - somaMeses(ini, n)) / DIA) + 1;
    return n + (resto >= 15 ? 1 : 0);
  }
  function avosCalendario(ini, fim) { // meses do calendário com 15 dias ou mais de contrato
    var n = 0, m = new Date(Date.UTC(ini.getUTCFullYear(), ini.getUTCMonth(), 1));
    while (m <= fim) {
      var prox = new Date(Date.UTC(m.getUTCFullYear(), m.getUTCMonth() + 1, 1));
      var a = m > ini ? m : ini, b = somaDias(prox, -1) < fim ? somaDias(prox, -1) : fim;
      if (Math.round((b - a) / DIA) + 1 >= 15) n++;
      m = prox;
    }
    return n;
  }
  var re = $('re-form');
  if (re) ligar(re, function () {
    var tipo = $('re-tipo').value, aviso = $('re-aviso').value, sal = num($('re-sal').value), adm = data($('re-adm').value), sai = data($('re-saida').value);
    var erro = !sal ? 'Informe o salário.' : !adm || !sai ? 'Informe as datas de admissão e de saída.' : sai < adm ? 'A saída precisa ser depois da admissão.' : '';
    $('re-erro').textContent = erro; $('re-erro').hidden = !erro; $('re-res').hidden = !!erro;
    if (erro) return;
    var anos = 0;
    while (somaMeses(adm, 12 * (anos + 1)) <= sai) anos++;
    var diasAviso = Math.min(90, 30 + 3 * anos), v = [], obs = [], proj = sai, dia = sal / 30;
    // saldo de salário: mês cheio vale 30 dias
    var inicioMes = new Date(Date.UTC(sai.getUTCFullYear(), sai.getUTCMonth(), 1)), fimMes = somaDias(somaMeses(inicioMes, 1), -1);
    var dias = adm <= inicioMes && sai.getTime() === fimMes.getTime() ? 30 : Math.min(30, Math.round((sai - (adm > inicioMes ? adm : inicioMes)) / DIA) + 1);
    v.push(['Saldo de salário (' + dias + ' dias)', dia * dias]);
    if (aviso !== 'trab' && (tipo === 'sem' || tipo === 'acordo')) {
      var pagos = tipo === 'sem' ? diasAviso : diasAviso / 2;
      v.push(['Aviso prévio (' + String(pagos).replace('.', ',') + ' dias)', dia * pagos]);
      proj = somaDias(sai, Math.floor(pagos));
      obs.push('O aviso pago conta como tempo de contrato até ' + br(proj) + '.');
    }
    if (tipo === 'pedido' && aviso === 'ind') { v.push(['Desconto do aviso não cumprido', -sal]); obs.push('O desconto do aviso é o máximo que a empresa pode cobrar.'); }
    if (tipo !== 'justa') {
      var jan1 = new Date(Date.UTC(sai.getUTCFullYear(), 0, 1)), a13 = avosCalendario(adm > jan1 ? adm : jan1, proj);
      v.push(['13º proporcional (' + a13 + '/12)', sal * a13 / 12]);
    }
    var adiant = Math.max(0, num($('re-adiant').value));
    if (adiant) v.push(['13º já recebido', -adiant]);
    var venc = +$('re-venc').value;
    if (venc) v.push(['Férias vencidas + 1/3', sal * venc * 4 / 3]);
    if (tipo !== 'justa') {
      var af = avosAniversario(somaMeses(adm, 12 * anos), proj);
      v.push(['Férias proporcionais (' + af + '/12) + 1/3', sal * af / 12 * 4 / 3]);
    }
    var total = v.reduce(function (s, x) { return s + x[1]; }, 0);
    $('re-total').textContent = brl.format(Math.max(0, total));
    linhas('re-verbas', ['Verba', 'Valor bruto'], v.map(function (x) { return [x[0], brl.format(x[1])]; }));
    var dep = num($('re-fgts').value), est = !dep;
    if (est) dep = sal * 0.08 * avosAniversario(adm, sai) * (13 + 1 / 3) / 12;
    var pct = tipo === 'sem' ? 0.4 : tipo === 'acordo' ? 0.2 : 0, saque = tipo === 'sem' ? 1 : tipo === 'acordo' ? 0.8 : 0;
    $('re-fgtslinha').innerHTML = pct
      ? 'Multa do FGTS (' + pct * 100 + '%): <strong>' + brl.format(dep * pct) + '</strong>. ' + ($('re-sa').value === 'sim'
        ? 'O saldo fica retido, porque você está no saque-aniversário.' : 'Saque do saldo: até <strong>' + brl.format(dep * saque) + '</strong>.') +
        (est ? ' Estimativa com o salário atual em todo o contrato. Para maior precisão, informe o total depositado, que está no extrato do app FGTS.' : '')
      : 'Nesse tipo de saída não há multa nem saque do FGTS. O saldo continua seu para outras situações.';
    $('re-obs').textContent = obs.join(' ');
  });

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
