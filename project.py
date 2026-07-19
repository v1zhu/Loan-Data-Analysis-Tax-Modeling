# project.py


import pandas as pd
import numpy as np
np.set_printoptions(threshold=20, suppress=True, legacy='1.21')

from pathlib import Path

import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
pd.options.plotting.backend = 'plotly'

from IPython.display import display

# DSC 80 preferred styles
pio.templates["dsc80"] = go.layout.Template(
    layout=dict(
        margin=dict(l=30, r=30, t=30, b=30),
        autosize=True,
        width=600,
        height=400,
        xaxis=dict(showgrid=True),
        yaxis=dict(showgrid=True),
        title=dict(x=0.5, xanchor="center"),
    )
)
pio.templates.default = "simple_white+dsc80"
import warnings
warnings.filterwarnings("ignore")


# ---------------------------------------------------------------------
# QUESTION 1
# ---------------------------------------------------------------------


def clean_loans(loans):
    loans = loans.copy()
    loans['emp_title'] = loans['emp_title'].str.lower().str.strip()
    loans.loc[loans['emp_title'] == 'rn', 'emp_title'] = 'registered nurse'
    loans['issue_d'] = pd.to_datetime(loans['issue_d'])
    loans['term'] = loans['term'].str.split().apply(lambda x: int(x[0]))
    loans = loans.assign(
        term_end = loans.apply(lambda x: x['issue_d'] + pd.DateOffset(months = x['term']), axis = 1)
    )
    return loans


# ---------------------------------------------------------------------
# QUESTION 2
# ---------------------------------------------------------------------


def correlations(df, pairs):
    answer = pd.Series()
    for i in pairs:
        idx = "r_"+i[0]+'_'+i[1]
        value = (df[[i[0],i[1]]].corr(method = 'pearson')).iloc[0][1]
        answer[idx] = value
    return answer



# ---------------------------------------------------------------------
# QUESTION 3
# ---------------------------------------------------------------------


def create_boxplot(loans):
    loans_bins = loans.copy()
    bins = [580,670,740,800,850]
    label = {'credit_bins': 'Credit Score Range', 'int_rate': 'Interest Rate (%)', 'term': 'Loan Length (Months)' }
    fico_range = pd.cut(loans_bins['fico_range_low'], bins, right = False, include_lowest = True).astype(str)
    fig = px.box(
        loans.assign(credit_bins = fico_range).sort_values('credit_bins'),
        x = 'credit_bins',
        y = 'int_rate', 
        color = 'term', 
        color_discrete_map = {36: 'purple', 60: 'gold'}, 
        labels= label, 
        title = 'Interest Rate vs. Credit Score')
    return fig


# ---------------------------------------------------------------------
# QUESTION 4
# ---------------------------------------------------------------------


def ps_test(loans, N):
    has_ps = loans['int_rate'][loans['desc'].notnull()]
    no_ps = loans['int_rate'][loans['desc'].isnull()]
    
    obs_diff = has_ps.mean() - no_ps.mean()
    
    all_rates = loans['int_rate'].values
    n_with = len(has_ps)
    
    count = 0
    for _ in range(N):
        permuted = np.random.permutation(all_rates)
        perm_with = permuted[:n_with]
        perm_without = permuted[n_with:]
        
        perm_diff = perm_with.mean() - perm_without.mean()
        
        if perm_diff >= obs_diff:
            count += 1
    
    p_value = count / N
    return p_value
    
def missingness_mechanism():
    return 2
    
def other_missingness():
    return 4


# ---------------------------------------------------------------------
# QUESTION 5
# ---------------------------------------------------------------------


def tax_owed(income, brackets):
    owned = list(map(lambda x: True if x[1] < income else False, brackets))
    brackets = np.array(brackets)
    owned = brackets[owned]
    widths = np.diff(owned[:,1], append=income)
    answer = sum(widths * owned[:,0])
    return answer


# ---------------------------------------------------------------------
# QUESTION 6
# ---------------------------------------------------------------------


def clean_state_taxes(state_taxes_raw):
    state_taxes_raw = state_taxes_raw.copy()
    state_taxes_raw = state_taxes_raw.dropna(how = 'all')
    state_taxes_raw.loc[state_taxes_raw['State'].str.contains("\(", na = False), 'State'] = np.nan
    state_taxes_raw['State'] = state_taxes_raw['State'].ffill()
    state_taxes_raw['Rate'] = (state_taxes_raw['Rate'].str.strip("%").fillna(0).replace('none', 0)
                              .astype(float) / 100)
    state_taxes_raw['Rate'] = round(state_taxes_raw['Rate'],2)
    state_taxes_raw['Lower Limit'] = (state_taxes_raw['Lower Limit'].str.strip("$")
                                    .str.replace(",", "")
                                    .fillna(0).astype(int))
    return state_taxes_raw


# ---------------------------------------------------------------------
# QUESTION 7
# ---------------------------------------------------------------------


def state_brackets(state_taxes):
    state_taxes = state_taxes.copy()
    state_taxes['bracket_list'] = list(zip(state_taxes['Rate'], state_taxes['Lower Limit']))
    state_taxes = state_taxes.groupby(['State'])[['bracket_list']].agg(list)
    return state_taxes

    
def combine_loans_and_state_taxes(loans, state_taxes):
    # Start by loading in the JSON file.
    # state_mapping is a dictionary; use it!
    import json
    state_mapping_path = Path('data') / 'state_mapping.json'
    with open(state_mapping_path, 'r') as f:
        state_mapping = json.load(f)
        
    # Now it's your turn:
    loans = loans.copy()
    loans.rename(columns={'addr_state': 'State'}, inplace=True)

    taxes = state_brackets(state_taxes)
    taxes = taxes.reset_index()
    taxes['State'] = taxes['State'].replace(state_mapping)

    merged = pd.merge(
    loans, taxes,
    on=['State'],
    how='left')
    return merged


# ---------------------------------------------------------------------
# QUESTION 8
# ---------------------------------------------------------------------


def find_disposable_income(loans_with_state_taxes):
    FEDERAL_BRACKETS = [
     (0.1, 0), 
     (0.12, 11000), 
     (0.22, 44725), 
     (0.24, 95375), 
     (0.32, 182100),
     (0.35, 231251),
     (0.37, 578125)
    ]
    loans_with_state_taxes = loans_with_state_taxes.copy()
    loans_with_state_taxes = loans_with_state_taxes.assign(
    federal_tax_owed = loans_with_state_taxes.apply(lambda x: tax_owed(x['annual_inc'], FEDERAL_BRACKETS), axis = 1))
    loans_with_state_taxes = loans_with_state_taxes.assign(
    state_tax_owed = loans_with_state_taxes.apply(lambda x: tax_owed(x['annual_inc'], x['bracket_list']), axis = 1))
    loans_with_state_taxes = loans_with_state_taxes.assign(
    disposable_income = loans_with_state_taxes.apply(lambda x: x['annual_inc'] - x['federal_tax_owed'] - x['state_tax_owed'], axis = 1))
    return loans_with_state_taxes


# ---------------------------------------------------------------------
# QUESTION 9
# ---------------------------------------------------------------------


def aggregate_and_combine(loans, keywords, quantitative_column, categorical_column):
    loans = loans.copy()
    final_df = pd.DataFrame()
    for i in keywords:
        new_loans = loans[loans['emp_title'].str.contains(i)]
        temp_loans = new_loans.groupby(categorical_column)[[quantitative_column]].agg('mean')
        temp_loans.loc['Overall'] = new_loans[quantitative_column].mean()
        temp_loans.rename(columns = {quantitative_column: f'{i}_mean_{quantitative_column}'}, inplace = True)
        if final_df.empty:
            final_df = temp_loans
        else:
            final_df = final_df.merge(temp_loans, left_index=True, right_index=True, how='outer')

    rows = [r for r in final_df.index if r != 'Overall'] + ['Overall']
    final_df = final_df.reindex(rows)
    return final_df


# ---------------------------------------------------------------------
# QUESTION 10
# ---------------------------------------------------------------------


def exists_paradox(loans, keywords, quantitative_column, categorical_column):
    loans_df = aggregate_and_combine(loans,keywords, quantitative_column, categorical_column)
    part_1 = (loans_df.iloc[:-1, 0] > loans_df.iloc[:-1, 1]).sum()
    part_1_left = (part_1 == loans_df.shape[0] - 1)
    part_1_right = (part_1 == 0)
    part_2 =  loans_df.iloc[-1,0] > loans_df.iloc[-1,1]
    answer = (part_2 and part_1_right) or (not part_2 and part_1_left)
    return bool(answer)


    
def paradox_example(loans):
    return {
        'loans': loans,
        'keywords': ['nurse', 'teacher'],
        'quantitative_column': "int_rate",
        'categorical_column': 'verification_status'
    }
