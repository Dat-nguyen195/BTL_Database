"""Prepare a self-contained Vietnamese XeLaTeX report from verified project sources.
Compile from the project root with ./scripts/build_report_latex.sh --refresh-sources.
"""
from pathlib import Path
import json,re,shutil
from submission_queries import queries
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/report/latex'

def esc(v):
    return ''.join({'\\':r'\textbackslash{}','&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}'}.get(c,c) for c in str(v))
def write(name,text):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    # Narrative, layout and README are maintained by the group. Refreshing SQL
    # must never overwrite their work, including previously uncommitted edits.
    if name == 'main.tex' or name.startswith('sections/') or name == 'README.md':
        return
    if p.suffix == '.tex' and name != 'main.tex':
        text='% !TeX root = ../main.tex\n'+text.strip()
    p.write_text(text.strip()+'\n')
def routine_file(source,names,target):
    parts=[]
    for b in (ROOT/source).read_text().split('$$'):
        for name in names:
            m=re.search(r'CREATE (?:PROCEDURE|FUNCTION|TRIGGER) `?'+name+r'`?\b',b)
            if m:parts.append(b[m.start():].strip()+'$$')
    assert len(parts)==len(names),(source,names)
    write('sql/'+target,'DELIMITER $$\n\n'+'\n\n'.join(parts)+'\n\nDELIMITER ;')
def prepare_editorial_tables(bench):
    """Rebuild the data tables referenced by the group's edited chapter.

    Inputs are archived evidence, not a claim that the queries ran today.
    """
    def table(result, caption):
        columns = result['columns']
        if not columns:
            return ''
        rows = result['rows']
        spec = '@{}' + 'Y' * len(columns) + '@{}'
        lines = [r'\begin{table}[H]\centering\scriptsize',
                 r'\caption{' + esc(caption) + '}',
                 r'\begin{tabularx}{\linewidth}{' + spec + r'}\toprule',
                 ' & '.join(r'\allowbreak{}'.join(esc(part) for part in re.split(r'(?<=[a-z])(?=[A-Z])', c)) for c in columns) + r'\\\midrule']
        lines += [' & '.join(esc('NULL' if v is None else v) for v in row) + r'\\' for row in rows]
        lines.append(r'\bottomrule\end{tabularx}\end{table}')
        return '\n'.join(lines)

    for number in range(1, 6):
        suffix = f'{number:02}'
        data = json.loads((ROOT/'evidence/dbms'/f'q{suffix}_data.json').read_text())
        results = json.loads((ROOT/'evidence/dbms'/f'img_{number+3:02}_q{suffix}.json').read_text())
        write(f'generated/input_q{suffix}.tex', '\n'.join(
            table(item, f'Dữ liệu minh họa Q-P12-{suffix}, tập {i}')
            for i, item in enumerate(data['results'], 1)))
        write(f'generated/result_q{suffix}.tex', '\n'.join(
            table(item, f'Kết quả Q-P12-{suffix}') for item in results['results']))
    constraint = json.loads((ROOT/'evidence/dbms/img_02_dbms_constraints.json').read_text())
    codes = [str(item['errno']) for item in constraint['results'] if item.get('errno')]
    write('generated/cases_img_02_dbms_constraints.tex',
          'Hồ sơ kiểm chứng trước đây ghi nhận mã lỗi MySQL ' + ', '.join(codes) + '.\n' +
          table(constraint['results'][-1], 'Trạng thái máy sau các phép kiểm tra'))
    write('generated/index_comparison.tex',
          r'\begin{table}[H]\centering\caption{Số đo đã lưu của phép thử chỉ mục}' '\n'
          r'\begin{tabular}{lrr}\toprule Giai đoạn & Trung bình (ms) & Số dòng\\\midrule' '\n' +
          f"Trước & {bench['before']['mean_ms']:.3f} & {bench['before']['rows']} " + r'\\' + '\n' +
          f"Sau & {bench['after']['mean_ms']:.3f} & {bench['after']['rows']} " + r'\\\bottomrule' + '\n' +
          r'\end{tabular}\end{table}')
    benchmark5 = ROOT/'evidence/queries/five_index_benchmark_20261129.json'
    if benchmark5.exists():
        results = json.loads(benchmark5.read_text())
        lines = [r'\begin{table}[H]\centering\scriptsize',
                 r'\caption{Năm phép đo trên dữ liệu tổng hợp riêng}\label{tab:nam-chi-muc}',
                 r'\begin{tabular}{lrrr}\toprule Chỉ mục & Số dòng & Trước (ms) & Sau (ms)\\\midrule']
        details = []
        uses = {
            'ix_dich_vu_filter': 'Màn hình đặt dịch vụ: lọc thực đơn theo nhóm, trạng thái và giá.',
            'ix_don_thoi_diem': 'Thống kê đơn theo ngày đặt và kênh (Q-P12-03, UC-04): tìm đơn theo khoảng ngày đặt.',
            'ix_bien_lai_thanh_toan': 'Màn hình doanh thu: tìm biên lai theo thời điểm thanh toán.',
            'ix_vi_nguoi_thoi_diem': 'Lịch sử ví hội viên (UC-05): tìm giao dịch hội viên theo thời gian.',
            'ix_ca_khoang': 'Màn hình báo cáo lịch ca: tìm các ca giao với khoảng thời gian cần xem.',
        }
        screens = ROOT/'evidence/dbms/sqltools_20261129'
        screen_target = OUT/'assets/index5'
        screen_target.mkdir(parents=True, exist_ok=True)
        for case in results['cases']:
            index_name = case['index'].split()[2]
            lines.append(esc(index_name) + f" & {case['before']['rows']} & {case['before']['mean_ms']:.3f} & {case['after']['mean_ms']:.3f} " + r'\\')
            write('sql/measure_'+index_name+'.sql', case['query']+';\n\n'+case['index']+';')
            for phase in ('before', 'after'):
                write('sql/measure_'+index_name+'_'+phase+'.txt', case[phase]['plan'])
            details.append(r'\subsection{Phép đo ' + esc(index_name) + '}')
            details.append(esc(uses[index_name]))
            details.append(r'\sqlinput{sql/measure_'+index_name+r'.sql}{Truy vấn và lệnh tạo chỉ mục}')
            for phase, desc in [('before', 'trước'), ('after', 'sau')]:
                image = screens/(index_name+'_'+phase+'.png')
                if image.exists():
                    shutil.copy2(image, screen_target/image.name)
                    details.append(r'\begin{figure}[H]\centering\includegraphics[width=\linewidth]{assets/index5/'+image.name+r'}\caption{SQLTools, kế hoạch '+desc+' chỉ mục '+esc(index_name)+r'}\label{fig:index5-'+index_name+'-'+phase+r'}\end{figure}')
                details.append(r'\sqlinput{sql/measure_'+index_name+'_'+phase+r'.txt}{EXPLAIN ANALYZE '+desc+' khi tạo chỉ mục}')
        lines.append(r'\bottomrule\end{tabular}\end{table}')
        write('generated/five_index_comparison.tex', '\n'.join(lines))
        write('generated/five_index_details.tex', '\n'.join(details))

def prepare_sqltools_evidence():
    target = OUT / 'assets/sqltools_20261129'
    target.mkdir(parents=True, exist_ok=True)
    sections = '\n'.join(path.read_text() for path in (OUT / 'sections').glob('*.tex'))
    for name in set(re.findall(r'\\snapshot\{([^}]+)\}', sections)):
        source = ROOT / 'evidence/dbms/sqltools_20261129' / (name + '.png')
        shutil.copy2(source, target / source.name)


def prepare_cli_evidence():
    cli_images = ROOT/'evidence/dbms/cli_20261120'
    if cli_images.is_dir():
        cli_target = OUT/'assets/cli'
        cli_target.mkdir(parents=True, exist_ok=True)
        cli_sections = []
        for source in sorted(cli_images.glob('*.png')):
            sql_source = source.with_suffix('.sql')
            if not sql_source.exists():
                raise FileNotFoundError(sql_source)
            shutil.copy2(source, cli_target/source.name)
            # Reuse a report SQL file only if its bytes match this evidence.
            # A later change to the canonical query must not rewrite history.
            candidates = sorted((OUT/'sql').glob('Q-P12-*.sql')) + sorted((OUT/'sql').glob('demo_*.sql'))
            match = next((p for p in candidates if p.read_bytes() == sql_source.read_bytes()), None)
            sql_name = match.name if match else 'cli_'+sql_source.name
            if match is None:
                shutil.copy2(sql_source, OUT/'sql'/sql_name)
            cli_sections.append(r'\subsection{' + esc(source.stem) + '}')
            cli_sections.append(r'\sqlinput{sql/'+sql_name+r'}{Câu lệnh MySQL đã thực thi}')
            cli_sections.append(r'\begin{figure}[H]\centering\includegraphics[width=\linewidth,height=.65\textheight,keepaspectratio]{assets/cli/'+source.name+r'}\caption{Cửa sổ MySQL CLI: '+esc(source.stem)+r'}\label{fig:cli-'+source.stem+r'}\end{figure}')
        write('generated/cli_details.tex', '\n'.join(cli_sections))

def prepare_team_assignments():
    columns = ('2410694', '2410696', '2413095', '2410709', '2413181')
    team = json.loads((OUT / 'team_assignments.json').read_text())
    contributions = team['contribution_percent']
    if set(contributions) != set(columns):
        raise ValueError('Contribution table must contain all five members')
    confirmed = [percent for percent in contributions.values() if percent is not None]
    if any(type(percent) not in (int, float) or not 0 <= percent <= 100 for percent in confirmed):
        raise ValueError('Enter percentages between 0 and 100, or null')
    if len(confirmed) == len(columns) and abs(sum(confirmed) - 100) > 1e-6:
        raise ValueError('Confirmed percentages must add up to 100')
    definitions = []
    for member in columns:
        percent = contributions[member]
        rendered = r'\textemdash{}' if percent is None else str(percent).removesuffix('.0').replace('.', ',') + r'\%'
        definitions.append(r'\expandafter\def\csname contribution@' + member + r'\endcsname{' + rendered + '}')
    write('generated/team_contributions.tex', '\n'.join(definitions))

    sections = {
        '1': 'Phần 1 (10 điểm)',
        '2': 'Phần 2 (10 điểm)',
        '3': 'Phần 3 (10 điểm)',
        'extra': 'Phần thêm',
    }
    grouped_rows = {part: [] for part in sections}
    for entry in team['assignments']:
        assignee = entry['assignee_mssv']
        if assignee is not None and assignee not in columns:
            raise ValueError(f'Unknown assignee: {assignee}')
        marks = ['x' if assignee == member else '' for member in columns]
        code = esc(entry['code'])
        points = entry.get('rubric_points')
        if points is not None:
            code += r'\newline (' + esc(points) + ' đ)'
        grouped_rows[entry['part']].append(
            ' & '.join([code, esc(entry['task']), *marks]) + r'\\'
        )
    rows = []
    for part, tasks in grouped_rows.items():
        if tasks:
            rule = r'\midrule' if rows else ''
            title = r'\textbf{' + esc(sections[part]) + '}'
            header_cells = ([r'\multicolumn{2}{@{}l}{' + title + '}'] + [r'Điểm:\par\rule{8mm}{.3pt}'] * len(columns)
                            if part != 'extra' else [r'\multicolumn{7}{@{}l@{}}{' + title + '}'])
            rows.append(rule + ' & '.join(header_cells) + r'\\*')
            if len(tasks) <= 3:
                tasks = [row + '*' for row in tasks[:-1]] + tasks[-1:]
            rows.extend(tasks)
    write('generated/team_assignment_rows.tex', r'\newcommand{\teamassignmentrows}{%' + '\n' + '\n'.join(rows) + '\n}')
    header = ' & '.join(r'\textbf{' + member + '}' for member in columns)
    write('generated/team_assignment_header.tex', header)


def prepare_recent_verification():
    evidence = ROOT / 'evidence/dbms/vscode_20261121'
    images = OUT / 'assets/vscode'
    images.mkdir(parents=True, exist_ok=True)
    for name in ('01_metadata.png', 'zip_B_inserted.png', 'zip_C_revenue.png'):
        image = evidence / name
        if image.is_file():
            shutil.copy2(image, images / name)


def prepare():
    prepare_team_assignments()
    prepare_recent_verification()
    for d in ['assets/dbms','assets/eer','sections','diagrams','sql']: (OUT/d).mkdir(parents=True,exist_ok=True)
    app_images = ROOT/'evidence/app/p3_20261129'
    if app_images.is_dir():
        (OUT/'assets/app').mkdir(parents=True, exist_ok=True)
        for source in app_images.glob('*.png'):
            shutil.copy2(source, OUT/'assets/app'/source.name)
    for i,p in enumerate(sorted((ROOT/'database/01_schema').glob('*.sql')),1):shutil.copy2(p,OUT/'sql'/p.name)
    shutil.copy2(ROOT/'database/demo/04_khu_vuc.sql', OUT/'sql'/'demo_chuan_hoa_khu_vuc.sql')
    shutil.copy2(ROOT/'database/06_procedures/06_edit_order_lines.sql', OUT/'sql'/'edit_order_lines.sql')
    for path,target in [('database/02_constraints/01_constraints.sql','constraints.sql'),('database/03_indexes/01_indexes.sql','indexes.sql')]:shutil.copy2(ROOT/path,OUT/'sql'/target)
    for key,q in queries().items():write('sql/'+key+'.sql',q)
    routines=[('database/06_procedures/04_khu_vuc_crud.sql',['sp_khu_vuc_insert'],'insert.sql'),('database/06_procedures/04_khu_vuc_crud.sql',['sp_khu_vuc_update'],'update.sql'),('database/06_procedures/04_khu_vuc_crud.sql',['sp_khu_vuc_delete'],'delete.sql'),('database/08_triggers/01_history.sql',['tr_bien_lai_tien_may_update','tr_bien_lai_tien_may_delete'],'trigger_receipt.sql'),('database/08_triggers/03_order_detail_triggers.sql',['tr_chi_tiet_goi_dich_vu_after_insert','tr_chi_tiet_goi_dich_vu_after_update','tr_chi_tiet_goi_dich_vu_after_delete'],'trigger_total.sql'),('database/06_procedures/05_reports_p12.sql',['sp_bao_cao_doanh_thu_ngay'],'report_revenue.sql'),('database/06_procedures/05_reports_p12.sql',['sp_bao_cao_ton_dich_vu'],'report_stock.sql'),('database/07_functions/02_functions_p12.sql',['fn_tong_chi_vi_rong'],'fn_wallet.sql'),('database/07_functions/02_functions_p12.sql',['fn_tong_tien_don'],'fn_order.sql')]
    for source,names,target in routines:routine_file(source,names,target)
    routine_file('database/08_triggers/01_history.sql',
                 ['tr_chi_tiet_goi_dich_vu_insert','tr_chi_tiet_goi_dich_vu_update','tr_chi_tiet_goi_dich_vu_delete'],
                 'trigger_total_before.sql')
    bench=json.loads((ROOT/'evidence/queries/index_benchmark_20261129.json').read_text())
    for phase in ['before','after']:write('sql/plan_'+phase+'.txt',bench[phase]['plan'])
    for source in (ROOT/'evidence/dbms').glob('*.sql'):
        target = OUT/'sql'/('demo_'+source.name)
        if target.exists() or any('sql/'+target.name in p.read_text() for p in (OUT/'sections').glob('*.tex')):
            shutil.copy2(source, target)
    prepare_sqltools_evidence()
    prepare_editorial_tables(bench)
    # Preserve hand-maintained vector diagrams; rebuilding SQL must not reset their layout.
    for name in ['styles','architecture','crud_insert','crud_update','crud_delete','receipt','order_total','revenue','stock','wallet','order']:
        if not (OUT/'diagrams'/(name+'.tex')).is_file():
            raise FileNotFoundError('Missing report diagram: '+name)
    print('Prepared self-contained LaTeX source:',OUT)

if __name__=='__main__':prepare()
