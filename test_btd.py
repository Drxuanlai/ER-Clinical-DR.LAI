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
