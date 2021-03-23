from frappe import _

def get_data():
	return {
		'heatmap': True,
		'heatmap_message': _('This is based on the Time Sheets created against this project'),
		# 'fieldname': 'construction_supplier_quotation',
		'transactions': [
			{
				'label': _(''),
				'items': ['Equipment Contract']
			},
		
			
		]
	}
