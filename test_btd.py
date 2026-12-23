import pytest
from decimal import Decimal
from btd_calculator import calculate

@pytest.mark.parametrize('drug,amount,volume,weight,dose,expected', [
 ('Noradrenaline',4,50,60,'0.1','4.5'),
 ('Adrenaline',4,50,60,'0.1','4.5'),
 ('Dobutamine',250,50,60,5,'3.6'),
 ('Dopamine',200,50,60,5,'4.5'),
 ('Milrinone',10,50,60,'0.375','6.75'),
 ('Vasopressin',20,50,60,'0.03','4.5'),
 ('Nicardipine',25,50,60,5,'10'),
 ('Nitroglycerin',50,50,60,10,'0.6'),
 ('Clevidipine',25,50,60,2,'4'),
])
def test_forward_and_reverse(drug,amount,volume,weight,dose,expected):
    r=calculate(drug,amount,volume,weight,dose)
    assert r['result']==Decimal(expected)
    back=calculate(drug,amount,volume,weight,r['result'],'rate_to_dose')
    assert abs(back['result']-Decimal(dose)) < Decimal('0.000000001')

@pytest.mark.parametrize('kwargs', [
    dict(drug_name='Noradrenaline',amount=4,final_volume_ml=0,weight_kg=60,value='.1'),
    dict(drug_name='Noradrenaline',amount=4,final_volume_ml=50,weight_kg=0,value='.1'),
    dict(drug_name='Noradrenaline',amount=4,final_volume_ml=50,weight_kg=60,value='NaN'),
    dict(drug_name='Noradrenaline',amount=4,final_volume_ml=50,weight_kg=60,value=-1),
    dict(drug_name='Clevidipine',amount=25,final_volume_ml=100,weight_kg=60,value=2),
    dict(drug_name='Nicardipine',amount=25,final_volume_ml=50,weight_kg=60,value=2,direction='foo'),
])
def test_invalid(kwargs):
    with pytest.raises(ValueError): calculate(**kwargs)

from btd_calculator import dose_table, rate_table, parse_levels, formula_text

@pytest.mark.parametrize('drug,amount,volume,weight,levels,expected', [
    ('Noradrenaline',4,50,60,['0.05','0.1','0.2'],['2.25','4.5','9']),
    ('Nicardipine',25,50,1,['2.5','5','7.5'],['5','10','15']),
    ('Vasopressin',20,50,1,['0.01','0.03'],['1.5','4.5']),
    ('Nitroglycerin',50,50,1,['10','20'],['0.6','1.2']),
])
def test_dose_ladder(drug,amount,volume,weight,levels,expected):
    actual = dose_table(drug,amount,volume,weight,levels)
    assert [r['rate_ml_h'] for r in actual] == list(map(Decimal,expected))
    reverse = rate_table(drug,amount,volume,weight,[r['rate_ml_h'] for r in actual])
    assert [r['dose'] for r in reverse] == list(map(Decimal,levels))

@pytest.mark.parametrize('text', ['NaN;2','-1;2','1;;2','', '1;inf'])
def test_bad_level_input(text):
    with pytest.raises(ValueError): parse_levels(text)

def test_decimal_separator():
    assert parse_levels('0.05; 0.10\n0.15') == [Decimal('.05'), Decimal('.1'), Decimal('.15')]

def test_too_many_levels():
    with pytest.raises(ValueError): parse_levels(';'.join(['1']*31))

def test_formula_by_unit():
    assert 'cân nặng' in formula_text('Dobutamine')
    assert 'đơn vị/mL' in formula_text('Vasopressin')
    assert 'mg/giờ' in formula_text('Nicardipine')
