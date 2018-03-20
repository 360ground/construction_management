from frappe import _

def get_data():
	return {
		'fieldname': 'bid_opportunity',
		'transactions': [
			{
				'label': _('Bidding Opportunity'),
				'items': ['Site Visit Guide', 
				'Bid Preparation Activities', 
				'Technical Evaluation Checklist', 
				'Financial Evaluation Checklist', 
				# 'Material Planning'
				]
			}
		]
	}
