"""CSV automation project analysis; Python 3.10+."""
import argparse, csv, math, html
from pathlib import Path
from collections import Counter

FIELDS = ['company','project','investment_vnd','actual_fte','progress','status','note']

def analyze(path, wage=14_000_000):
    if not math.isfinite(wage) or wage <= 0: raise ValueError('월 인건비는 양수여야 합니다.')
    rows=[]; seen=set()
    with open(path, encoding='utf-8-sig', newline='') as f:
        reader=csv.DictReader(f)
        if not set(FIELDS).issubset(reader.fieldnames or []): raise ValueError('필수 CSV 열 누락')
        for n,r in enumerate(reader,2):
            try:
                if any(r[k] is None for k in FIELDS): raise ValueError('누락된 값')
                company,project=r['company'].strip(),r['project'].strip()
                if not company or not project or (company,project) in seen: raise ValueError('빈 이름 또는 중복 과제')
                inv,fte,p=map(float,(r['investment_vnd'],r['actual_fte'],r['progress']))
                if not all(map(math.isfinite,(inv,fte,p))) or inv<0 or fte<0 or not 0<=p<=100: raise ValueError('수치 범위 오류')
                status=r['status'].strip()
                if status not in ('완료','진행','지연') or (status=='완료')!=(p==100): raise ValueError('상태/진척률 불일치')
                saving=fte*wage
                rows.append(dict(company=company,project=project,investment_vnd=inv,actual_fte=fte,progress=p,status=status,note=r['note'],monthly_saving_vnd=saving,payback_months=inv/saving if saving else None))
                seen.add((company,project))
            except (ValueError,TypeError) as e: raise ValueError(f'{n}행: {e}') from e
    if not rows: raise ValueError('입력 데이터 없음')
    return rows

def summarize(rows):
    inv=sum(r['investment_vnd'] for r in rows); saving=sum(r['monthly_saving_vnd'] for r in rows)
    counts=Counter(r['status'] for r in rows)
    return dict(companies=len({r['company'] for r in rows}),total=len(rows),counts=counts,completion=100*counts['완료']/len(rows),investment=inv,fte=sum(r['actual_fte'] for r in rows),saving=saving,payback=inv/saving if saving else None)

def fmt(x): return '산정 불가' if x is None else f'{x:,.1f}'

def generate(rows,out):
    out=Path(out); out.mkdir(parents=True,exist_ok=True); s=summarize(rows)
    with (out/'analysis.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    metrics=[('협력사',f"{s['companies']}개사"),('과제',f"{s['total']}건"),('완료율',f"{s['completion']:.1f}%"),('실제 절감 인력',f"{s['fte']:g}명"),('투자비',f"{s['investment']:,.0f} VND"),('월 절감액',f"{s['saving']:,.0f} VND"),('회수기간',fmt(s['payback'])+'개월' if s['payback'] is not None else '산정 불가')]
    lines=['# 자동화 과제 주간보고서','', '가상 데이터 기준 / 단순 투자 회수기간','']+[f'- {k}: {v}' for k,v in metrics]
    lines+=['','## 진행 현황']+[f'- {k}: {s["counts"][k]}건' for k in ('완료','진행','지연')]+['','## 후속 조치']+[f'- {r["company"]} / {r["project"]}: {r["note"]}' for r in rows if r['status']!='완료']
    (out/'weekly_report.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    esc=html.escape
    cards=''.join(f'<div class="card"><small>{esc(k)}</small><h2>{esc(v)}</h2></div>' for k,v in metrics)
    bars=''.join(f'<div class="bar"><span>{k} {s["counts"][k]}건</span><i style="width:{100*s["counts"][k]/s["total"]}%"></i></div>' for k in ('완료','진행','지연'))
    table=''.join('<tr>'+''.join(f'<td>{esc(str(v))}</td>' for v in [r['company'],r['project'],r['status'],f"{r['progress']:g}%",fmt(r['payback_months'])])+ '</tr>' for r in rows)
    (out/'dashboard.html').write_text(f'''<!doctype html><html lang="ko"><meta charset="utf-8"><title>자동화 과제 대시보드</title><style>body{{font:16px sans-serif;background:#f0f4f8;color:#17324d;margin:36px}}.grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}}.card,section{{background:white;padding:18px;border-radius:10px}}h2{{margin:8px 0}}section{{margin-top:18px}}.bar{{margin:12px 0}}i{{display:block;height:14px;background:#217c83;border-radius:3px}}table{{width:100%;border-collapse:collapse}}td,th{{padding:10px;border-bottom:1px solid #ddd;text-align:left}}small{{color:#53677c}}</style><h1>협력사 자동화 과제 대시보드</h1><p>가상 데이터 · 실제 성인화 기준 · 단순 투자 회수기간</p><div class="grid">{cards}</div><section><h3>과제 진행 현황</h3>{bars}</section><section><h3>과제별 분석</h3><table><tr><th>업체</th><th>과제</th><th>상태</th><th>진척률</th><th>회수기간(개월)</th></tr>{table}</table></section></html>''',encoding='utf-8')
    return s

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('--input',default='sample_data.csv'); parser.add_argument('--out',default='output'); parser.add_argument('--wage',type=float,default=14_000_000)
    args=parser.parse_args()
    try: s=generate(analyze(args.input,args.wage),args.out)
    except (ValueError,OSError) as e: parser.exit(1,f'오류: {e}\n')
    print(f"완료: {s['total']}건 / 완료율 {s['completion']:.1f}% / 회수기간 {fmt(s['payback'])}개월")
