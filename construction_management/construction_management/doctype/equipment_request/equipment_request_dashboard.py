from frappe import _

def get_data():
	return {
		
		# 'fieldname': 'equipment_request',
		'transactions': [
			{
				'label': _(''),
				'items': ['Construction Supplier Quotation', 'Purchase Order', 'Equipment Contract']
			},
			{
				'label': _(''),
				'items': [ 'Request Driver', 'Transport Request','Delivery Note'] # 'Request Driver', 'Transport Request'
			},
			{
				'label': _('Equipment'),
				'items': ['Equipment Movement']
			},


		]
	}
