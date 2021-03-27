from frappe import _

def get_data():
	return {
		'heatmap': True,
		'heatmap_message': _('This is based on the Time Sheets created against this project'),
		'fieldname': 'equipment_profile',
		'transactions': [
			{
				'label': _('Contract'),
				'items': ['Equipment Contract']
			},

			{
				'label': _('Cost'),
				'items': ['Equipment Cost Entry', 'Insurance Information' , 'Project History', 'Maintenance History']
			},
			{
                'label': _('Driver History'),
                'items': ['Equipment Movement']
            }
		]
	}
