from frappe import _

def get_data():
	return {
		'heatmap': True,
		'heatmap_message': _('This is based on the Time Sheets created against this project'),
		'fieldname': 'equipment_request',
		'transactions': [
			{
				'label': _(''),
				'items': ['Construction Supplier Quotation', 'Purchase Order', 'Equipment Contract']
			},
			{
				'label': _(''),
				'items': ['Request Driver', 'Transport Request', 'Delivery Note']
			},
			{
				'label': _('Equipment'),
				'items': ['Equipment Movement']
			},


		]
	}
