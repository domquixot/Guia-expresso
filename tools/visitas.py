#!/usr/bin/env python3
"""Visitas do guiaexpresso.com.br (Cloudflare Web Analytics). Uso: CF_API_TOKEN=... python3 visitas.py"""
import json, os, sys, urllib.request
from datetime import datetime, timedelta, timezone

API = "https://api.cloudflare.com/client/v4"
TOKEN = os.environ.get("CF_API_TOKEN", "").strip()
HOST = "guiaexpresso.com.br"
BR = timezone(timedelta(hours=-3))


def req(path, body=None):
    r = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None,
                               headers={"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=30))


def main():
    if not TOKEN:
        sys.exit("sem CF_API_TOKEN")
    conta = req("/accounts")["result"][0]["id"]
    sites = req(f"/accounts/{conta}/rum/site_info/list?per_page=100")["result"]
    site = next(s for s in sites if HOST in (s.get("host") or s.get("ruleset", {}).get("zone_name", "")))
    tag = site["site_tag"]
    agora = datetime.now(BR)
    hoje0 = agora.replace(hour=0, minute=0, second=0, microsecond=0)
    q = """query($a:String!,$f:AccountRumPageloadEventsAdaptiveGroupsFilter_InputObject){viewer{accounts(filter:{accountTag:$a}){
      tot:rumPageloadEventsAdaptiveGroups(limit:1,filter:$f){count sum{visits}}
      dia:rumPageloadEventsAdaptiveGroups(limit:31,filter:$f,orderBy:[date_ASC]){count sum{visits} dimensions{date}}
      pag:rumPageloadEventsAdaptiveGroups(limit:5,filter:$f,orderBy:[count_DESC]){count dimensions{requestPath}}
      ref:rumPageloadEventsAdaptiveGroups(limit:5,filter:$f,orderBy:[count_DESC]){count dimensions{refererHost}}}}}"""

    def periodo(ini, fim):
        f = {"siteTag": tag, "datetime_geq": ini.astimezone(timezone.utc).isoformat(), "datetime_lt": fim.astimezone(timezone.utc).isoformat()}
        d = req("/graphql", {"query": q, "variables": {"a": conta, "f": f}})
        if d.get("errors"):
            sys.exit(json.dumps(d["errors"])[:500])
        return d["data"]["viewer"]["accounts"][0]

    ontem = periodo(hoje0 - timedelta(days=1), hoje0)
    sete = periodo(hoje0 - timedelta(days=7), hoje0)
    hoje = periodo(hoje0, agora)
    tot = lambda x: (x["tot"][0]["sum"]["visits"], x["tot"][0]["count"]) if x["tot"] else (0, 0)
    print(f"Ontem: {tot(ontem)[0]} visitas, {tot(ontem)[1]} páginas vistas")
    print(f"Hoje até agora: {tot(hoje)[0]} visitas")
    print(f"Últimos 7 dias: {tot(sete)[0]} visitas, {tot(sete)[1]} páginas vistas")
    print("Por dia: " + ", ".join(f"{g['dimensions']['date'][8:]}/{g['dimensions']['date'][5:7]}={g['sum']['visits']}" for g in sete["dia"]))
    print("Mais vistas (7d): " + "; ".join(f"{g['dimensions']['requestPath']} ({g['count']})" for g in sete["pag"]))
    print("Origem (7d): " + "; ".join(f"{g['dimensions']['refererHost'] or 'direto'} ({g['count']})" for g in sete["ref"]))


if __name__ == "__main__":
    main()
