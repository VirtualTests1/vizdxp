import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import re
import io
import base64
from pandas.api.types import is_numeric_dtype, is_string_dtype, is_datetime64_any_dtype, is_bool_dtype, is_float_dtype
from vizdxp.graphs import scatter_plot, goscatter_plot, bar_plot, pie_plot, heatmap_plot, histogram_plot, box_plot
import os

st.set_page_config(
    page_title="vizdxp",
    page_icon=":koala:",
    layout="wide",
    initial_sidebar_state="expanded",
)

def local_css(file_name):
    with open(file_name) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
	
target_css = os.path.join(os.path.dirname(__file__), 'style.css')

local_css(target_css)

st.markdown('<style>div.Widget.row-widget.stRadio> div{flex-direction:row;}</style>', unsafe_allow_html=True)

OPTION_TRANSLATIONS = {
    'en': {
        'agg_none': 'None',
        'agg_mean': 'Mean',
        'agg_sum': 'Sum',
        'agg_count': 'Count',
        'scatter_markers': 'Markers',
        'scatter_lines': 'Lines',
        'scatter_markers_lines': 'Markers+Lines',
        'bar_relative': 'Relative',
        'bar_stack': 'Stack',
        'bar_group': 'Group',
        'bar_overlay': 'Overlay',
        'pie_xaxis': 'X-axis',
        'pie_yaxis': 'Y-axis',
        'hist_count': 'Count',
        'hist_percent': 'Percent',
        'hist_probability': 'Probability',
        'hist_density': 'Density',
        'hist_prob_density': 'Probability Density',
        'hist_xaxis': 'X-axis',
        'hist_yaxis': 'Y-axis',
        'hist_both': 'X and Y-axis',
        'box_false': 'None',
        'box_all': 'All',
        'box_outliers': 'Outliers',
        'box_suspected': 'Suspected Outliers',
        'chart_default': 'Default',
        'chart_scatter': 'Scatter',
        'chart_bar': 'Bar',
        'chart_pie': 'Pie',
        'chart_heatmap': 'Heatmap',
        'chart_histogram': 'Histogram',
        'chart_box': 'Box',
        'chart_multi': 'Multi Y-axis Scatter',
    },
    'zh': {
        'agg_none': '无',
        'agg_mean': '平均值',
        'agg_sum': '求和',
        'agg_count': '计数',
        'scatter_markers': '标记点',
        'scatter_lines': '线条',
        'scatter_markers_lines': '标记点+线条',
        'bar_relative': '相对',
        'bar_stack': '堆叠',
        'bar_group': '分组',
        'bar_overlay': '覆盖',
        'pie_xaxis': 'X轴',
        'pie_yaxis': 'Y轴',
        'hist_count': '计数',
        'hist_percent': '百分比',
        'hist_probability': '概率',
        'hist_density': '密度',
        'hist_prob_density': '概率密度',
        'hist_xaxis': 'X轴',
        'hist_yaxis': 'Y轴',
        'hist_both': 'X和Y轴',
        'box_false': '无',
        'box_all': '全部',
        'box_outliers': '异常值',
        'box_suspected': '疑似异常值',
        'chart_default': '默认',
        'chart_scatter': '散点图',
        'chart_bar': '柱状图',
        'chart_pie': '饼图',
        'chart_heatmap': '热力图',
        'chart_histogram': '直方图',
        'chart_box': '箱线图',
        'chart_multi': '多Y轴散点图',
    }
}

AGG_VALUE_MAP = {
    'agg_none': 'None',
    'agg_mean': 'mean',
    'agg_sum': 'sum',
    'agg_count': 'count',
}

SCATTER_MODE_MAP = {
    'scatter_markers': 'markers',
    'scatter_lines': 'lines',
    'scatter_markers_lines': 'markers+lines',
}

BAR_MODE_MAP = {
    'bar_relative': 'relative',
    'bar_stack': 'stack',
    'bar_group': 'group',
    'bar_overlay': 'overlay',
}

PIE_AXIS_MAP = {
    'pie_xaxis': 'xaxis',
    'pie_yaxis': 'yaxis',
}

HIST_NORM_MAP = {
    'hist_count': 'count',
    'hist_percent': 'percent',
    'hist_probability': 'probability',
    'hist_density': 'density',
    'hist_prob_density': 'probability density',
}

HIST_AXIS_MAP = {
    'hist_xaxis': 'xaxis',
    'hist_yaxis': 'yaxis',
    'hist_both': 'x and yaxis',
}

BOX_POINTS_MAP = {
    'box_false': 'False',
    'box_all': 'all',
    'box_outliers': 'outliers',
    'box_suspected': 'suspectedoutliers',
}

BOX_AXIS_MAP = {
    'hist_xaxis': 'xaxis',
    'hist_yaxis': 'yaxis',
    'hist_both': 'x and yaxis',
}

CHART_TYPE_MAP = {
    'chart_default': 'default',
    'chart_scatter': 'scatter',
    'chart_bar': 'bar',
    'chart_pie': 'pie',
    'chart_heatmap': 'heatmap',
    'chart_histogram': 'histogram',
    'chart_box': 'box',
    'chart_multi': 'multi_yaxis_scatter',
}

TRANSLATIONS = {
    'en': {
        'upload_data': 'Upload data in csv, excel or json format',
        'go_to': 'Go-To',
        'getting_started': 'Getting started',
        'dataset_stats': 'Dataset stats',
        'visual_data_explorer': 'Visual data explorer',
        'report': 'Report',
        'welcome': 'Welcome.',
        'thanks_message': 'A **big heartfelt Thanks** for your time in trying our tiny-simple-data visualization tool.<br>\n\n<p>vizdxp is an open-source web app designed via streamlit weaved with plotly library. <span class="fontteal"><b>Its incredibly Simple - Just drag & drop any csv/excel/json and explore the data visually.</b></span> By default the application will figure out better visualization based on user selections. Feel free to customize as needed. </p>\n\n<b>Advantages</b>\n- **Simple** and quick for any <span class="fontteal">**Exploratory Data Analysis**</span>\n- Create interactive <span class="fontteal">**Dashboard web app within minutes**</span> from any csv/excel/json and share the findings\n- <span class="fontteal">**Deploy**</span> it as a web application in your own workstations too\n- By <span class="fontteal">**Default**</span> - chart types and aggregations are applied based on columns selected by user, null rows are removed, Date fields are converted to multiple subfields\n- Highly <span class="fontteal">**Customizable**</span>\n- No more static reports<br>',
        'suggestions_message': 'Please provide your valuable suggestions, feature requests, notifying issues in [github](https://github.com/Vinothsuku/vizdxp)',
        'contact': 'contact: vizdxp@gmail.com',
        'num_records': 'Number of records',
        'few_rows': 'Few rows from the dataset',
        'quick_stats': 'Quick stats',
        'few_stats': 'Few stats on the dataset',
        'visual_data_explorer_title': 'Visual data explorer.',
        'color_palette': 'Color Palette',
        'lets_do': 'Let\'s do',
        'plot_1': 'Plot 1',
        'plot_2': 'Plot 2',
        'select_xaxis': 'select xaxis',
        'select_yaxis': 'select yaxis',
        'addn_col': 'Addn col for color coding / zaxis',
        'different_columns': 'Pls choose different columns in x and y axis for generating plots',
        'generate_plot_1': 'Generate Plot 1',
        'generate_plot_2': 'Generate Plot 2',
        'aggregate_options': 'Aggregate options [bar and scatter]',
        'chart_type': 'Chart Type',
        'scatter_mode': 'Scatter Mode',
        'bar_mode': 'Bar Mode',
        'pie_plot_on': 'Pie plot on',
        'error_zaxis': 'Error: Pls choose zaxis as well in the side pane for generating heatmap',
        'aggregate_options_zaxis': 'Aggregate options by zaxis [heatmap] ',
        'histogram_norm': 'Histogram Norm',
        'histogram_on': 'Histogram on',
        'box_plot_points': 'Box plot data points',
        'boxplot_on': 'Boxplot on',
        'select_multiple_yaxis': 'Select multiple yaxis traces-',
        'text_area_observations': 'Text area for marking observations',
        'select_xaxis_2': 'select xaxis ',
        'select_yaxis_2': 'select yaxis ',
        'addn_col_2': 'Addn col for color coding / zaxis',
        'aggregate_options_2': 'Aggregate options - [bar and scatter]',
        'chart_type_2': 'Chart Type: ',
        'histogram_norm_2': 'Histogram Norm ',
        'histogram_on_2': 'Histogram on ',
        'box_plot_points_2': 'Box plot points Norm ',
        'boxplot_on_2': 'Boxplot on ',
        'select_multiple_yaxis_2': 'Select multiple yaxis traces ',
        'text_area_details': 'Text area to provide addn details ',
        'language': 'Language',
        'export_chart': 'Export Chart',
        'export_format': 'Export Format',
        'export_page': 'Export Page as HTML',
        'data_filter': 'Data Filter',
        'filter_column': 'Filter Column',
        'filter_operator': 'Operator',
        'filter_value': 'Value',
        'add_filter': 'Add Filter',
        'clear_filters': 'Clear Filters',
        'delete_filter': 'Delete Filter',
        'no_none': 'None',
        'equals': 'Equals',
        'not_equals': 'Not Equals',
        'greater_than': 'Greater Than',
        'less_than': 'Less Than',
        'greater_equal': 'Greater or Equal',
        'less_equal': 'Less or Equal',
        'contains': 'Contains',
        'not_contains': 'Not Contains',
        'is_null': 'Is Null',
        'is_not_null': 'Is Not Null',
        'download': 'Download',
        'select_sheet': 'Select Excel Sheet',
        'filter_applied': 'Filters Applied',
        'no_data': 'No data available after filtering. Please adjust your filters.',
        'original_records': 'Original records',
        'delete': 'Delete',
        'download_html': 'Download HTML',
        'html_generated': 'HTML page generated successfully! Click below to download.',
    },
    'zh': {
        'upload_data': '上传CSV、Excel或JSON格式的数据',
        'go_to': '导航到',
        'getting_started': '快速入门',
        'dataset_stats': '数据集统计',
        'visual_data_explorer': '可视化数据探索',
        'report': '报告',
        'welcome': '欢迎使用。',
        'thanks_message': '**衷心感谢**您试用我们这个简洁的数据可视化工具。<br>\n\n<p>vizdxp是一个基于Streamlit和Plotly库构建的开源Web应用。<span class="fontteal"><b>使用非常简单 - 只需拖放任何CSV/Excel/JSON文件，即可进行数据可视化探索。</b></span>默认情况下，应用程序会根据用户选择自动确定最佳可视化方式。您也可以根据需要进行自定义。</p>\n\n<b>优势</b>\n- 对于任何<span class="fontteal">**探索性数据分析**</span>都**简单**快捷\n- 从任何CSV/Excel/JSON文件在几分钟内创建交互式<span class="fontteal">**仪表板Web应用**</span>并分享发现\n- 也可以在您自己的工作站上<span class="fontteal">**部署**</span>为Web应用程序\n- <span class="fontteal">**默认**</span>情况下 - 根据用户选择的列应用图表类型和聚合，删除空行，日期字段转换为多个子字段\n- 高度<span class="fontteal">**可定制**</span>\n- 不再需要静态报告<br>',
        'suggestions_message': '请在[GitHub](https://github.com/Vinothsuku/vizdxp)上提供您宝贵的建议、功能请求或问题反馈',
        'contact': '联系邮箱: vizdxp@gmail.com',
        'num_records': '记录数量',
        'few_rows': '数据集中的几行数据',
        'quick_stats': '快速统计',
        'few_stats': '数据集的一些统计信息',
        'visual_data_explorer_title': '可视化数据探索器。',
        'color_palette': '颜色调色板',
        'lets_do': '开始操作',
        'plot_1': '图表1',
        'plot_2': '图表2',
        'select_xaxis': '选择X轴',
        'select_yaxis': '选择Y轴',
        'addn_col': '用于颜色编码的附加列 / Z轴',
        'different_columns': '请在X轴和Y轴选择不同的列来生成图表',
        'generate_plot_1': '生成图表1',
        'generate_plot_2': '生成图表2',
        'aggregate_options': '聚合选项 [柱状图和散点图]',
        'chart_type': '图表类型',
        'scatter_mode': '散点图模式',
        'bar_mode': '柱状图模式',
        'pie_plot_on': '饼图基于',
        'error_zaxis': '错误：请在侧边栏中也选择Z轴来生成热力图',
        'aggregate_options_zaxis': '按Z轴聚合选项 [热力图]',
        'histogram_norm': '直方图标准化',
        'histogram_on': '直方图基于',
        'box_plot_points': '箱线图数据点',
        'boxplot_on': '箱线图基于',
        'select_multiple_yaxis': '选择多个Y轴轨迹-',
        'text_area_observations': '用于标记观察结果的文本区域',
        'select_xaxis_2': '选择X轴',
        'select_yaxis_2': '选择Y轴',
        'addn_col_2': '用于颜色编码的附加列 / Z轴',
        'aggregate_options_2': '聚合选项 - [柱状图和散点图]',
        'chart_type_2': '图表类型：',
        'histogram_norm_2': '直方图标准化',
        'histogram_on_2': '直方图基于',
        'box_plot_points_2': '箱线图数据点',
        'boxplot_on_2': '箱线图基于',
        'select_multiple_yaxis_2': '选择多个Y轴轨迹',
        'text_area_details': '用于提供附加详情的文本区域',
        'language': '语言',
        'export_chart': '导出图表',
        'export_format': '导出格式',
        'export_page': '导出页面为HTML',
        'data_filter': '数据筛选',
        'filter_column': '筛选列',
        'filter_operator': '操作符',
        'filter_value': '值',
        'add_filter': '添加筛选',
        'clear_filters': '清除筛选',
        'delete_filter': '删除筛选',
        'no_none': '无',
        'equals': '等于',
        'not_equals': '不等于',
        'greater_than': '大于',
        'less_than': '小于',
        'greater_equal': '大于等于',
        'less_equal': '小于等于',
        'contains': '包含',
        'not_contains': '不包含',
        'is_null': '为空',
        'is_not_null': '不为空',
        'download': '下载',
        'select_sheet': '选择Excel工作表',
        'filter_applied': '已应用筛选',
        'no_data': '筛选后无可用数据，请调整筛选条件。',
        'original_records': '原始记录数',
        'delete': '删除',
        'download_html': '下载HTML',
        'html_generated': 'HTML页面已成功生成！点击下方下载。',
    }
}

def get_text(key):
    lang = st.session_state.get('language', 'en')
    return TRANSLATIONS[lang].get(key, key)

def get_option_text(key):
    lang = st.session_state.get('language', 'en')
    return OPTION_TRANSLATIONS[lang].get(key, key)

if 'language' not in st.session_state:
    st.session_state.language = 'en'
if 'filters' not in st.session_state:
    st.session_state.filters = []
if 'fig1' not in st.session_state:
    st.session_state.fig1 = None
if 'fig2' not in st.session_state:
    st.session_state.fig2 = None
if 'html_exported' not in st.session_state:
    st.session_state.html_exported = False
if 'html_content' not in st.session_state:
    st.session_state.html_content = None
if 'uploaded_file_name' not in st.session_state:
    st.session_state.uploaded_file_name = None
if 'uploaded_file_content' not in st.session_state:
    st.session_state.uploaded_file_content = None
if 'uploaded_file_type' not in st.session_state:
    st.session_state.uploaded_file_type = None
if 'uploaded_file_bytes' not in st.session_state:
    st.session_state.uploaded_file_bytes = None

def get_file_uploader_css():
    lang = st.session_state.get('language', 'en')
    if lang == 'zh':
        return """
        <style>
        div[data-testid="stFileUploaderDropzone"] > div:first-child {
            visibility: hidden;
            position: relative;
        }
        div[data-testid="stFileUploaderDropzone"] > div:first-child::after {
            visibility: visible;
            position: absolute;
            top: 0;
            left: 0;
            content: "拖放文件到此处";
        }
        div[data-testid="stFileUploaderDropzone"] button {
            visibility: hidden;
            position: relative;
        }
        div[data-testid="stFileUploaderDropzone"] button::after {
            visibility: visible;
            position: absolute;
            top: 0;
            left: 0;
            content: "浏览文件";
            background-color: #ff4b4b;
            color: white;
            padding: 4px 16px;
            border-radius: 4px;
            border: none;
        }
        div[data-testid="stFileUploaderDropzone"] button:hover::after {
            background-color: #ff2b2b;
        }
        small[data-testid="stFileUploaderFileSize"] {
            visibility: hidden;
            position: relative;
        }
        </style>
        """
    else:
        return ""

hide_streamlit_style = """
            <style>
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            </style>
            """
st.markdown(hide_streamlit_style, unsafe_allow_html=True)
st.markdown(get_file_uploader_css(), unsafe_allow_html=True)

@st.cache_data(show_spinner=False)
def convert_date(df):
    df = df.apply(lambda label: pd.to_datetime(label, errors='ignore')
        if label.dtypes == object
        else label, axis=0)
    return df

@st.cache_data(show_spinner=False)
def process_date(df):
    for label,content in df.items():
        if is_datetime64_any_dtype(content):
            df[label].fillna(value=0)
            fld = df[label]
            targ_pre = re.sub('[Dd]ate$', '', label)
            attr = ['Year', 'Month', 'Day', 'Dayofweek', 'Dayofyear','Quarter']
            for n in attr: df[targ_pre + n] = getattr(fld.dt, n.lower())

@st.cache_data(show_spinner=False)
def load_dataset_csv(df):
    df_raw = pd.read_csv(df, low_memory=False, encoding='latin-1')
    df_raw.dropna(how='all', inplace=True)
    rows = df_raw.shape[0]; cols = df_raw.shape[1]
    return df_raw, rows, cols

@st.cache_data(show_spinner=False)
def load_dataset_excel(df, sheet_name=0):
    df_raw = pd.read_excel(df, sheet_name=sheet_name, engine='openpyxl')
    df_raw.dropna(how='all', inplace=True)
    rows = df_raw.shape[0]; cols = df_raw.shape[1]
    return df_raw, rows, cols

@st.cache_data(show_spinner=False)
def load_dataset_json(df):
    df_raw = pd.read_json(df)
    df_raw.dropna(how='all', inplace=True)
    rows = df_raw.shape[0]; cols = df_raw.shape[1]
    return df_raw, rows, cols

def load_dataset(file, file_type, sheet_name=0):
    if file_type == 'csv':
        return load_dataset_csv(file)
    elif file_type == 'excel':
        return load_dataset_excel(file, sheet_name)
    elif file_type == 'json':
        return load_dataset_json(file)
    else:
        return load_dataset_csv(file)

@st.cache_data(show_spinner=False)
def fillna_values(df):
    for label,content in df.items():
        if is_string_dtype(content):
            df[label].fillna(value='Null', inplace=True)
    return df

def export_chart(fig, format_type, filename='chart'):
    if fig is None:
        return None
    
    buffer = io.BytesIO()
    
    if format_type == 'PNG':
        fig.write_image(buffer, format='png', engine='kaleido')
    elif format_type == 'SVG':
        fig.write_image(buffer, format='svg', engine='kaleido')
    elif format_type == 'PDF':
        fig.write_image(buffer, format='pdf', engine='kaleido')
    elif format_type == 'JPG':
        fig.write_image(buffer, format='jpg', engine='kaleido')
    
    buffer.seek(0)
    return buffer

def get_excel_sheets(file):
    try:
        xl = pd.ExcelFile(file)
        return xl.sheet_names
    except:
        return ['Sheet1']

def is_valid_dataframe(df):
    if df is None:
        return False
    if not isinstance(df, pd.DataFrame):
        return False
    if df.empty:
        return False
    if len(df.columns) == 0:
        return False
    return True

def apply_filters(df, filters, valid_columns=None):
    if not is_valid_dataframe(df):
        return df
    
    if not filters:
        return df
    
    filtered_df = df.copy()
    
    for f in filters:
        col = f['column']
        op = f['operator']
        val = f.get('value', '')
        
        if col not in filtered_df.columns:
            continue
        
        if valid_columns and col not in valid_columns:
            continue
        
        try:
            if op == 'equals':
                if is_numeric_dtype(filtered_df[col]):
                    try:
                        filtered_df = filtered_df[filtered_df[col] == float(val)]
                    except:
                        pass
                else:
                    filtered_df = filtered_df[filtered_df[col] == val]
            
            elif op == 'not_equals':
                if is_numeric_dtype(filtered_df[col]):
                    try:
                        filtered_df = filtered_df[filtered_df[col] != float(val)]
                    except:
                        pass
                else:
                    filtered_df = filtered_df[filtered_df[col] != val]
            
            elif op == 'greater_than':
                if is_numeric_dtype(filtered_df[col]):
                    try:
                        filtered_df = filtered_df[filtered_df[col] > float(val)]
                    except:
                        pass
            
            elif op == 'less_than':
                if is_numeric_dtype(filtered_df[col]):
                    try:
                        filtered_df = filtered_df[filtered_df[col] < float(val)]
                    except:
                        pass
            
            elif op == 'greater_equal':
                if is_numeric_dtype(filtered_df[col]):
                    try:
                        filtered_df = filtered_df[filtered_df[col] >= float(val)]
                    except:
                        pass
            
            elif op == 'less_equal':
                if is_numeric_dtype(filtered_df[col]):
                    try:
                        filtered_df = filtered_df[filtered_df[col] <= float(val)]
                    except:
                        pass
            
            elif op == 'contains':
                filtered_df = filtered_df[filtered_df[col].astype(str).str.contains(str(val), na=False)]
            
            elif op == 'not_contains':
                filtered_df = filtered_df[~filtered_df[col].astype(str).str.contains(str(val), na=False)]
            
            elif op == 'is_null':
                filtered_df = filtered_df[filtered_df[col].isnull()]
            
            elif op == 'is_not_null':
                filtered_df = filtered_df[~filtered_df[col].isnull()]
        except Exception as e:
            continue
    
    return filtered_df

def get_option_list(option_keys, value_map):
    lang = st.session_state.get('language', 'en')
    options = []
    for key in option_keys:
        display = OPTION_TRANSLATIONS[lang].get(key, key)
        options.append((display, value_map[key]))
    return options

def get_display_options(option_keys, value_map):
    lang = st.session_state.get('language', 'en')
    display_to_value = {}
    value_to_display = {}
    for key in option_keys:
        display = OPTION_TRANSLATIONS[lang].get(key, key)
        value = value_map[key]
        display_to_value[display] = value
        value_to_display[value] = display
    return display_to_value, value_to_display

def render_filter_controls(df_raw, key_prefix):
    if not is_valid_dataframe(df_raw):
        return
    
    with st.expander(get_text('data_filter'), expanded=False):
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            filter_col = st.selectbox(get_text('filter_column'), [''] + list(df_raw.columns), key=f'filter_col_{key_prefix}')
        
        operators = [
            ('', ''),
            ('equals', get_text('equals')),
            ('not_equals', get_text('not_equals')),
            ('greater_than', get_text('greater_than')),
            ('less_than', get_text('less_than')),
            ('greater_equal', get_text('greater_equal')),
            ('less_equal', get_text('less_equal')),
            ('contains', get_text('contains')),
            ('not_contains', get_text('not_contains')),
            ('is_null', get_text('is_null')),
            ('is_not_null', get_text('is_not_null')),
        ]
        
        with col2:
            filter_op = st.selectbox(
                get_text('filter_operator'),
                [op[1] for op in operators],
                key=f'filter_op_{key_prefix}'
            )
        
        op_map = {op[1]: op[0] for op in operators}
        actual_op = op_map.get(filter_op, '')
        
        needs_value = actual_op not in ['', 'is_null', 'is_not_null']
        
        with col3:
            if needs_value and filter_col:
                if is_numeric_dtype(df_raw[filter_col]):
                    filter_val = st.number_input(get_text('filter_value'), key=f'filter_val_{key_prefix}', value=0.0)
                else:
                    filter_val = st.text_input(get_text('filter_value'), key=f'filter_val_{key_prefix}')
            else:
                filter_val = st.text_input(get_text('filter_value'), key=f'filter_val_{key_prefix}_disabled', disabled=True)
        
        with col4:
            st.markdown('<br>', unsafe_allow_html=True)
            if st.button(get_text('add_filter'), key=f'add_filter_{key_prefix}'):
                if filter_col and actual_op:
                    st.session_state.filters.append({
                        'column': filter_col,
                        'operator': actual_op,
                        'value': filter_val if needs_value else ''
                    })
                    st.rerun()
        
        if st.session_state.filters:
            st.markdown(f"**{get_text('filter_applied')}:**")
            for i, f in enumerate(st.session_state.filters):
                col_a, col_b = st.columns([4, 1])
                with col_a:
                    op_display = None
                    for op in operators:
                        if op[0] == f['operator']:
                            op_display = op[1]
                            break
                    st.write(f"{i+1}. {f['column']} - {op_display or f['operator']} - {f.get('value', '')}")
                with col_b:
                    if st.button(get_text('delete'), key=f'del_filter_{key_prefix}_{i}'):
                        st.session_state.filters.pop(i)
                        st.rerun()
        
        if st.button(get_text('clear_filters'), key=f'clear_filters_{key_prefix}'):
            st.session_state.filters = []
            st.rerun()

def main():
    prodheader = "<div><span class='fontteal'><span class='bold'>vizdxp</span></div>"
    st.sidebar.markdown(prodheader, unsafe_allow_html=True)
    
    lang = st.sidebar.radio(
        get_text('language'),
        ('English', '中文'),
        index=0 if st.session_state.language == 'en' else 1
    )
    if lang == '中文':
        if st.session_state.language != 'zh':
            st.session_state.language = 'zh'
            st.rerun()
    else:
        if st.session_state.language != 'en':
            st.session_state.language = 'en'
            st.rerun()
    
    df_file = st.sidebar.file_uploader(
        get_text('upload_data'),
        type=['csv', 'xlsx', 'xls', 'json']
    )
    
    if df_file is not None:
        file_name = df_file.name
        file_bytes = df_file.getvalue()
        file_name_lower = file_name.lower()
        if file_name_lower.endswith('.csv'):
            detected_file_type = 'csv'
        elif file_name_lower.endswith(('.xlsx', '.xls')):
            detected_file_type = 'excel'
        elif file_name_lower.endswith('.json'):
            detected_file_type = 'json'
        else:
            detected_file_type = 'csv'
        
        if (st.session_state.uploaded_file_name != file_name or 
            st.session_state.uploaded_file_type != detected_file_type):
            st.session_state.uploaded_file_name = file_name
            st.session_state.uploaded_file_type = detected_file_type
            st.session_state.uploaded_file_bytes = file_bytes
            st.session_state.filters = []
    
    active_df_file = None
    active_file_type = None
    active_file_name = None
    
    if df_file is not None:
        active_df_file = df_file
        active_file_type = st.session_state.uploaded_file_type
        active_file_name = st.session_state.uploaded_file_name
    elif st.session_state.uploaded_file_bytes is not None:
        active_df_file = io.BytesIO(st.session_state.uploaded_file_bytes)
        active_file_type = st.session_state.uploaded_file_type
        active_file_name = st.session_state.uploaded_file_name
    
    page = st.sidebar.radio(
        get_text('go_to'),
        (get_text('getting_started'), get_text('dataset_stats'), get_text('visual_data_explorer'), get_text('report')),
        key="page_selection"
    )
    
    df_raw = None
    filtered_df = None
    rows = 0
    cols = 0
    excel_sheets = None
    
    if active_df_file is not None:
        if active_file_type == 'excel':
            excel_sheets = get_excel_sheets(active_df_file)
            if hasattr(active_df_file, 'seek'):
                active_df_file.seek(0)
    
    if page == get_text('getting_started'):
        st.markdown("# " + get_text('welcome'))
        st.markdown(get_text('thanks_message'), unsafe_allow_html=True)
        st.markdown(get_text('suggestions_message'), unsafe_allow_html=True)
        st.sidebar.markdown("")
        st.sidebar.markdown("")
        st.sidebar.markdown("<br><br><br> <br><br><br><br> <br><br><br><br><br> <br><br><br><br><br> ", unsafe_allow_html=True)
        st.sidebar.markdown("")
        st.sidebar.markdown("### " + get_text('contact'))
    
    if active_df_file is not None:
        sheet_name = 0
        if active_file_type == 'excel' and excel_sheets:
            if len(excel_sheets) > 1:
                sheet_name = st.sidebar.selectbox(get_text('select_sheet'), excel_sheets)
        
        if hasattr(active_df_file, 'seek'):
            active_df_file.seek(0)
        df_raw, rows, cols = load_dataset(active_df_file, active_file_type, sheet_name)
        
        if page == get_text('dataset_stats'):
            render_filter_controls(df_raw, 'stats')
            
            filtered_df = apply_filters(df_raw, st.session_state.filters)
            
            st.markdown("# " + get_text('dataset_stats') + ".")
            
            if is_valid_dataframe(filtered_df):
                st.markdown(f"- {get_text('num_records')}: **{filtered_df.shape[0]}** ({get_text('original_records')}: {rows})")
                st.markdown("<style>p{color:#008ae6;}</style>", unsafe_allow_html=True)
                st.markdown('**' + get_text('few_rows') + '**', unsafe_allow_html=True)
                st.write(filtered_df.astype('object').head(5))
                stats_n = st.checkbox(get_text('quick_stats'))
                if stats_n:
                    st.markdown('**' + get_text('few_stats') + '**')
                    try:
                        st.write(filtered_df.describe(include='all').T, width=600, height=900)
                    except Exception as e:
                        st.warning("无法生成统计信息：数据格式可能不正确。")
            else:
                st.warning(get_text('no_data'))
                st.markdown(f"- {get_text('original_records')}: **{rows}**")
        
        elif page == get_text('visual_data_explorer'):
            render_filter_controls(df_raw, 'viz')
            
            filtered_df = apply_filters(df_raw, st.session_state.filters)
            filtered_df = convert_date(filtered_df)
            process_date(filtered_df)
            filtered_df = fillna_values(filtered_df)
            
            color_palettes = ('Viridis','Cividis','Inferno', 'Plasma', 'Electric', 'Rainbow', 'Sunset','Purpor','Teal','Dense', 'Deep','Speed')
            clrchk = st.sidebar.selectbox(get_text('color_palette'), color_palettes)
            viz_page = st.sidebar.radio(get_text('lets_do'),(get_text('plot_1'), get_text('plot_2')), key="plot_selection")
            st.markdown("# " + get_text('visual_data_explorer_title'))
            
            if not is_valid_dataframe(filtered_df):
                st.warning(get_text('no_data'))
                st.markdown(f"- {get_text('original_records')}: **{rows}**")
            else:
                if st.session_state.filters:
                    st.info(f"{get_text('filter_applied')}: {filtered_df.shape[0]} 行 ({get_text('original_records')}: {rows} 行)")
                
                col_list = list(filtered_df.columns)
                col_list.insert(0, get_text('no_none'))
                
                agg_options_full = list(AGG_VALUE_MAP.keys())
                agg_options_limited = ['agg_none', 'agg_count']
                
                scatter_mode_options = list(SCATTER_MODE_MAP.keys())
                bar_mode_options = list(BAR_MODE_MAP.keys())
                pie_axis_options = list(PIE_AXIS_MAP.keys())
                hist_norm_options = list(HIST_NORM_MAP.keys())
                hist_axis_options = list(HIST_AXIS_MAP.keys())
                box_points_options = list(BOX_POINTS_MAP.keys())
                chart_type_options = list(CHART_TYPE_MAP.keys())
                
                if viz_page == get_text('plot_1'):
                    x_axis1 = st.sidebar.selectbox(get_text('select_xaxis'), (filtered_df.columns), 1)
                    y_axis1 = st.sidebar.selectbox(get_text('select_yaxis'), (filtered_df.columns), 2)
                    z_axis1 = st.sidebar.selectbox(get_text('addn_col'), (col_list))
                    
                    if x_axis1 == y_axis1:
                        st.error(get_text('different_columns'))
                    
                    plot1 = st.checkbox(get_text('generate_plot_1'), key='Plot1_Generate')
                    
                    z_is_none = z_axis1 == get_text('no_none')
                    y_is_numeric = is_numeric_dtype(filtered_df[y_axis1])
                    
                    if z_is_none and y_is_numeric:
                        agg_display_list = [get_option_text(k) for k in agg_options_full]
                        agg_selected_display = st.radio(get_text('aggregate_options'), agg_display_list, index=1, key="sidebar_agg_plot1")
                        acheck1 = AGG_VALUE_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == agg_selected_display][0]]
                    else:
                        agg_display_list = [get_option_text(k) for k in agg_options_limited]
                        agg_selected_display = st.radio(get_text('aggregate_options'), agg_display_list, index=1, key="sidebar_agg_plot2")
                        acheck1 = AGG_VALUE_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == agg_selected_display][0]]
                    
                    chart_display_list = [get_option_text(k) for k in chart_type_options]
                    chart_selected_display = st.sidebar.selectbox(get_text('chart_type'), chart_display_list, key="sidebar_chart_plot1")
                    charts = CHART_TYPE_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == chart_selected_display][0]]
                    
                    if plot1 and x_axis1 != y_axis1:
                        fig = None
                        try:
                            if charts=='default':
                                if filtered_df[x_axis1].nunique() > 100:
                                    scatter_display_list = [get_option_text(k) for k in scatter_mode_options]
                                    scatter_selected_display = st.radio(get_text('scatter_mode'), scatter_display_list, 0, key="scatter_m_radio")
                                    scmodechk1 = SCATTER_MODE_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == scatter_selected_display][0]]
                                    fig = scatter_plot(filtered_df, x_axis1, y_axis1, z_axis1, scmodechk1, aggfunc=acheck1, color=clrchk)
                                    st.plotly_chart(fig)
                                    st.session_state.fig1 = fig
                                else:
                                    bar_display_list = [get_option_text(k) for k in bar_mode_options]
                                    bar_selected_display = st.radio(get_text('bar_mode'), bar_display_list, key="bar_mode_radio")
                                    barmodechk1 = BAR_MODE_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == bar_selected_display][0]]
                                    fig = bar_plot(filtered_df, x_axis1, y_axis1, z_axis1, barmodechk1, aggfunc=acheck1, color=clrchk)
                                    st.plotly_chart(fig)
                                    st.session_state.fig1 = fig
                            elif charts =='scatter':
                                    scatter_display_list = [get_option_text(k) for k in scatter_mode_options]
                                    scatter_selected_display = st.radio(get_text('scatter_mode'), scatter_display_list, 0, key="scatter_m_radio")
                                    scmodechk1 = SCATTER_MODE_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == scatter_selected_display][0]]
                                    fig = scatter_plot(filtered_df, x_axis1, y_axis1,z_axis1, scmodechk1, aggfunc=acheck1, color=clrchk)
                                    st.plotly_chart(fig)
                                    st.session_state.fig1 = fig
                            elif charts =='bar':
                                bar_display_list = [get_option_text(k) for k in bar_mode_options]
                                bar_selected_display = st.radio(get_text('bar_mode'), bar_display_list, key="bar_mode_radio")
                                barmodechk1 = BAR_MODE_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == bar_selected_display][0]]
                                fig = bar_plot(filtered_df, x_axis1, y_axis1, z_axis1, barmodechk1, aggfunc=acheck1, color=clrchk)
                                st.plotly_chart(fig)
                                st.session_state.fig1 = fig
                            elif charts =='pie':
                                pie_display_list = [get_option_text(k) for k in pie_axis_options]
                                pie_selected_display = st.radio(get_text('pie_plot_on'), pie_display_list, 0, key="pie_axis_radio")
                                pieaxis = PIE_AXIS_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == pie_selected_display][0]]
                                fig = pie_plot(filtered_df, x_axis1, y_axis1, pieaxis, color=clrchk)
                                st.plotly_chart(fig)
                                st.session_state.fig1 = fig
                            elif charts == 'heatmap':
                                if z_axis1 == get_text('no_none'):
                                    st.error(get_text('error_zaxis'))
                                elif is_numeric_dtype(filtered_df[z_axis1]):
                                    htmap_display_list = [get_option_text(k) for k in ['agg_mean', 'agg_sum', 'agg_count']]
                                    htmap_selected_display = st.sidebar.radio(get_text('aggregate_options_zaxis'), htmap_display_list, key="heatmap_agg")
                                    htmap_agg1 = AGG_VALUE_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == htmap_selected_display][0]]
                                    fig = heatmap_plot(filtered_df, x_axis1, y_axis1, z_axis1, htmap_agg1, color=clrchk)
                                    st.plotly_chart(fig)
                                    st.session_state.fig1 = fig
                                else:
                                    fig = heatmap_plot(filtered_df, x_axis1, y_axis1, z_axis1, 'count', color=clrchk)
                                    st.plotly_chart(fig)
                                    st.session_state.fig1 = fig
                            elif charts == 'histogram':
                                hist_norm_display_list = [get_option_text(k) for k in hist_norm_options]
                                hist_norm_selected_display = st.radio(get_text('histogram_norm'), hist_norm_display_list, 0, key="hist_norm_radio")
                                histbox = HIST_NORM_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == hist_norm_selected_display][0]]
                                
                                hist_axis_display_list = [get_option_text(k) for k in hist_axis_options]
                                hist_axis_selected_display = st.radio(get_text('histogram_on'), hist_axis_display_list, 0, key="hist_axis_radio")
                                histaxis = HIST_AXIS_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == hist_axis_selected_display][0]]
                                
                                fig = histogram_plot(filtered_df, x_axis1, y_axis1, histbox, histaxis)
                                st.plotly_chart(fig)
                                st.session_state.fig1 = fig
                            elif charts == 'box':
                                box_points_display_list = [get_option_text(k) for k in box_points_options]
                                box_points_selected_display = st.radio(get_text('box_plot_points'), box_points_display_list, 1, key="box_points_radio")
                                boxpt = BOX_POINTS_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == box_points_selected_display][0]]
                                
                                box_axis_display_list = [get_option_text(k) for k in hist_axis_options]
                                box_axis_selected_display = st.radio(get_text('boxplot_on'), box_axis_display_list, 0, key="box_axis_radio")
                                boxaxis = HIST_AXIS_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == box_axis_selected_display][0]]
                                
                                fig = box_plot(filtered_df, x_axis1, y_axis1, boxpt, boxaxis)
                                st.plotly_chart(fig)
                                st.session_state.fig1 = fig
                            else:
                                selected_multiaxis = st.multiselect(get_text('select_multiple_yaxis'), filtered_df.columns)
                                fig = goscatter_plot(filtered_df,x_axis1, selected_multiaxis, aggfunc=acheck1)
                                st.plotly_chart(fig)
                                st.session_state.fig1 = fig
                        except Exception as e:
                            st.error(f"生成图表时出错: {str(e)}")
                            st.session_state.fig1 = None
                        
                        if st.session_state.fig1 is not None:
                            st.markdown(f"### {get_text('export_chart')}")
                            col1, col2 = st.columns(2)
                            with col1:
                                export_format = st.selectbox(get_text('export_format'), ['PNG', 'SVG', 'PDF', 'JPG'], key='export_format_1')
                            with col2:
                                st.markdown('<br>', unsafe_allow_html=True)
                                try:
                                    chart_buffer = export_chart(st.session_state.fig1, export_format)
                                    if chart_buffer:
                                        st.download_button(
                                            label=f"{get_text('download')} {export_format}",
                                            data=chart_buffer,
                                            file_name=f"chart1.{export_format.lower()}",
                                            mime=f"image/{export_format.lower()}" if export_format != 'PDF' else "application/pdf"
                                        )
                                except Exception as e:
                                    st.warning(f"导出图表时出错: {str(e)}")
                        
                        plot1_text = st.text_area(get_text('text_area_observations'), key="Plot1_textarea")
                else:
                    x_axis2 = st.sidebar.selectbox(get_text('select_xaxis_2'),(filtered_df.columns), 1, key="plt2_xaxis")
                    y_axis2 = st.sidebar.selectbox(get_text('select_yaxis_2'),(filtered_df.columns), 2, key="plt2_yaxis")
                    z_axis2 = st.sidebar.selectbox(get_text('addn_col_2'),(col_list), key="plt2_zaxis")
                    
                    if x_axis2 == y_axis2:
                        st.error(get_text('different_columns'))
                    
                    plot2 = st.checkbox(get_text('generate_plot_2'), key='Plot2_Generate')
                    
                    z_is_none = z_axis2 == get_text('no_none')
                    y_is_numeric = is_numeric_dtype(filtered_df[y_axis2])
                    
                    if z_is_none and y_is_numeric:
                        agg_display_list = [get_option_text(k) for k in agg_options_full]
                        agg_selected_display = st.radio(get_text('aggregate_options_2'), agg_display_list, index=1, key="sidebar_agg_plot2")
                        acheck2 = AGG_VALUE_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == agg_selected_display][0]]
                    else:
                        agg_display_list = [get_option_text(k) for k in agg_options_limited]
                        agg_selected_display = st.radio(get_text('aggregate_options_2'), agg_display_list, index=1, key="sidebar_agg_plot2b")
                        acheck2 = AGG_VALUE_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == agg_selected_display][0]]
                    
                    chart_display_list = [get_option_text(k) for k in chart_type_options]
                    chart_selected_display = st.sidebar.selectbox(get_text('chart_type_2'), chart_display_list, key="sb_chart_plot2")
                    charts2 = CHART_TYPE_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == chart_selected_display][0]]
                    
                    if plot2 and x_axis2 != y_axis2:
                        fig2 = None
                        try:
                            if charts2 =='default':
                                if filtered_df[x_axis2].nunique() > 100:
                                    scatter_display_list = [get_option_text(k) for k in scatter_mode_options]
                                    scatter_selected_display = st.radio(get_text('scatter_mode'), scatter_display_list, 0, key="scatter_m_radio2")
                                    scmodechk2 = SCATTER_MODE_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == scatter_selected_display][0]]
                                    fig2 = scatter_plot(filtered_df, x_axis2, y_axis2, z_axis2, scmodechk2, aggfunc=acheck2, color=clrchk)
                                    st.plotly_chart(fig2)
                                    st.session_state.fig2 = fig2
                                else:
                                    bar_display_list = [get_option_text(k) for k in bar_mode_options]
                                    bar_selected_display = st.radio(get_text('bar_mode'), bar_display_list, key="bar_mode_radio2")
                                    barmodechk2 = BAR_MODE_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == bar_selected_display][0]]
                                    fig2 = bar_plot(filtered_df, x_axis2, y_axis2, z_axis2, barmodechk2, aggfunc=acheck2, color=clrchk)
                                    st.plotly_chart(fig2)
                                    st.session_state.fig2 = fig2
                            elif charts2 =='scatter':
                                    scatter_display_list = [get_option_text(k) for k in scatter_mode_options]
                                    scatter_selected_display = st.radio(get_text('scatter_mode'), scatter_display_list, 0, key="scatter_m_radio2")
                                    scmodechk2 = SCATTER_MODE_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == scatter_selected_display][0]]
                                    fig2 = scatter_plot(filtered_df, x_axis2, y_axis2, z_axis2, scmodechk2, aggfunc=acheck2, color=clrchk)
                                    st.plotly_chart(fig2)
                                    st.session_state.fig2 = fig2
                            elif charts2 =='bar':
                                bar_display_list = [get_option_text(k) for k in bar_mode_options]
                                bar_selected_display = st.radio(get_text('bar_mode'), bar_display_list, key="bar_mode_radio2")
                                barmodechk2 = BAR_MODE_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == bar_selected_display][0]]
                                fig2 = bar_plot(filtered_df, x_axis2, y_axis2, z_axis2, barmodechk2, aggfunc=acheck2, color=clrchk)
                                st.plotly_chart(fig2)
                                st.session_state.fig2 = fig2
                            elif charts2 =='pie':
                                pie_display_list = [get_option_text(k) for k in pie_axis_options]
                                pie_selected_display = st.radio(get_text('pie_plot_on'), pie_display_list, 0, key="pie_axis_radio2")
                                pieaxis2 = PIE_AXIS_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == pie_selected_display][0]]
                                fig2 = pie_plot(filtered_df, x_axis2, y_axis2, pieaxis2, color=clrchk)
                                st.plotly_chart(fig2)
                                st.session_state.fig2 = fig2
                            elif charts2 == 'heatmap':
                                if z_axis2 == get_text('no_none'):
                                    st.error(get_text('error_zaxis'))
                                elif is_numeric_dtype(filtered_df[z_axis2]):
                                    htmap_display_list = [get_option_text(k) for k in ['agg_mean', 'agg_sum', 'agg_count']]
                                    htmap_selected_display = st.sidebar.radio(get_text('aggregate_options_zaxis'), htmap_display_list, key="heatmap_agg2")
                                    htmap_agg2 = AGG_VALUE_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == htmap_selected_display][0]]
                                    fig2 = heatmap_plot(filtered_df, x_axis2, y_axis2, z_axis2, htmap_agg2, color=clrchk)
                                    st.plotly_chart(fig2)
                                    st.session_state.fig2 = fig2
                                else:
                                    fig2 = heatmap_plot(filtered_df, x_axis2, y_axis2, z_axis2, 'count', color=clrchk)
                                    st.plotly_chart(fig2)
                                    st.session_state.fig2 = fig2
                            elif charts2 == 'histogram':
                                hist_norm_display_list = [get_option_text(k) for k in hist_norm_options]
                                hist_norm_selected_display = st.radio(get_text('histogram_norm_2'), hist_norm_display_list, 0, key="hist_norm_radio2")
                                histbox2 = HIST_NORM_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == hist_norm_selected_display][0]]
                                
                                hist_axis_display_list = [get_option_text(k) for k in hist_axis_options]
                                hist_axis_selected_display = st.radio(get_text('histogram_on_2'), hist_axis_display_list, 0, key="hist_axis_radio2")
                                histaxis2 = HIST_AXIS_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == hist_axis_selected_display][0]]
                                
                                fig2 = histogram_plot(filtered_df, x_axis2, y_axis2, histbox2, histaxis2)
                                st.plotly_chart(fig2)
                                st.session_state.fig2 = fig2
                            elif charts2 == 'box':
                                box_points_display_list = [get_option_text(k) for k in box_points_options]
                                box_points_selected_display = st.radio(get_text('box_plot_points_2'), box_points_display_list, 1, key="box_points_radio2")
                                boxpt2 = BOX_POINTS_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == box_points_selected_display][0]]
                                
                                box_axis_display_list = [get_option_text(k) for k in hist_axis_options]
                                box_axis_selected_display = st.radio(get_text('boxplot_on_2'), box_axis_display_list, 0, key="box_axis_radio2")
                                boxaxis2 = HIST_AXIS_MAP[[k for k, v in OPTION_TRANSLATIONS[st.session_state.language].items() if v == box_axis_selected_display][0]]
                                
                                fig2 = box_plot(filtered_df, x_axis2, y_axis2, boxpt2, boxaxis2)
                                st.plotly_chart(fig2)
                                st.session_state.fig2 = fig2
                            else:
                                selected_multiaxis2 = st.multiselect(get_text('select_multiple_yaxis_2'), filtered_df.columns)
                                fig2 = goscatter_plot(filtered_df,x_axis2, selected_multiaxis2, aggfunc=acheck2)
                                st.plotly_chart(fig2)
                                st.session_state.fig2 = fig2
                        except Exception as e:
                            st.error(f"生成图表时出错: {str(e)}")
                            st.session_state.fig2 = None
                        
                        if st.session_state.fig2 is not None:
                            st.markdown(f"### {get_text('export_chart')}")
                            col1, col2 = st.columns(2)
                            with col1:
                                export_format2 = st.selectbox(get_text('export_format'), ['PNG', 'SVG', 'PDF', 'JPG'], key='export_format_2')
                            with col2:
                                st.markdown('<br>', unsafe_allow_html=True)
                                try:
                                    chart_buffer2 = export_chart(st.session_state.fig2, export_format2)
                                    if chart_buffer2:
                                        st.download_button(
                                            label=f"{get_text('download')} {export_format2}",
                                            data=chart_buffer2,
                                            file_name=f"chart2.{export_format2.lower()}",
                                            mime=f"image/{export_format2.lower()}" if export_format2 != 'PDF' else "application/pdf"
                                        )
                                except Exception as e:
                                    st.warning(f"导出图表时出错: {str(e)}")
                        
                        plot2_text = st.text_area(get_text('text_area_details'), key="Plot2_textarea")
        else:
            st.markdown('')
    
    def generate_html_export():
        current_html = f"""
<!DOCTYPE html>
<html lang="{st.session_state.language}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>vizdxp - Visual Data Explorer</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #ffffff;
            color: #262730;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}
        h1 {{
            color: #008ae6;
            border-bottom: 2px solid #008ae6;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #008ae6;
        }}
        .info-box {{
            background-color: #f0f8ff;
            border-left: 4px solid #008ae6;
            padding: 15px;
            margin: 10px 0;
            border-radius: 4px;
        }}
        .warning-box {{
            background-color: #fff8e6;
            border-left: 4px solid #ffc107;
            padding: 15px;
            margin: 10px 0;
            border-radius: 4px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 15px 0;
        }}
        th, td {{
            border: 1px solid #ddd;
            padding: 10px;
            text-align: left;
        }}
        th {{
            background-color: #f8f9fa;
            font-weight: bold;
        }}
        tr:nth-child(even) {{
            background-color: #f8f9fa;
        }}
        .filter-item {{
            background-color: #e8f4f8;
            padding: 10px;
            margin: 5px 0;
            border-radius: 4px;
            border: 1px solid #b8daff;
        }}
        .footer {{
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
            color: #666;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>vizdxp - Visual Data Explorer</h1>
        <div class="info-box">
            <strong>{get_text('language')}:</strong> {'中文' if st.session_state.language == 'zh' else 'English'}
        </div>
"""
        
        if df_raw is not None:
            current_html += f"""
        <h2>{get_text('dataset_stats')}</h2>
        <div class="info-box">
            <strong>{get_text('num_records')}:</strong> {rows}<br>
"""
            if st.session_state.filters:
                current_html += f"""
            <strong>{get_text('filter_applied')}:</strong><br>
"""
                for i, f in enumerate(st.session_state.filters):
                    current_html += f"""
            <div class="filter-item">{i+1}. {f['column']} - {f['operator']} - {f.get('value', '')}</div>
"""
            current_html += """
        </div>
"""
        
        if is_valid_dataframe(filtered_df):
            current_html += f"""
        <h3>{get_text('few_rows')}</h3>
        <table>
            <thead>
                <tr>
"""
            for col in filtered_df.columns:
                current_html += f"<th>{col}</th>"
            current_html += """
                </tr>
            </thead>
            <tbody>
"""
            for idx, row in filtered_df.head(10).iterrows():
                current_html += "<tr>"
                for col in filtered_df.columns:
                    current_html += f"<td>{row[col]}</td>"
                current_html += "</tr>"
            current_html += """
            </tbody>
        </table>
"""
        
        current_html += f"""
        <div class="footer">
            <p>Generated by vizdxp - Open Source Visualization Tool</p>
            <p>Contact: vizdxp@gmail.com</p>
        </div>
    </div>
</body>
</html>
"""
        return current_html

    with st.sidebar:
        st.markdown("---")
        st.markdown(f"### {get_text('export_page')}")
        
        try:
            html_content = generate_html_export()
            st.download_button(
                label=get_text('download_html'),
                data=html_content,
                file_name='vizdxp_export.html',
                mime='text/html',
                key='export_page_btn'
            )
        except Exception as e:
            st.error(f"Error generating HTML: {str(e)}")

#if __name__ == "__main__":
main()
