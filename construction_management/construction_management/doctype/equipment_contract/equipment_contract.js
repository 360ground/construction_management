// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

function calculate_hourly_rate(frm){
	/**
	 var rate = null;
	 const unit = frm.doc.dur_unit;
	 const dur_rate = frm.doc.dur_unit_rate;
	 if(dur_rate != null){
		switch (unit) {
			case "Hourly":{
				rate = dur_rate;
				break;
			}
			case "Daily":{
				rate = (dur_rate / 24);
				break;
			}
			case "Weekly":{
				rate = (dur_rate / (24*7));
				break;
			}
			case "Monthly":{
				rate = (dur_rate / (24*7*4));
				break;
			}
			case "Yearly":{
				rate = (dur_rate / (24*365));
				break;
			}
		}
	}
	 if(rate != null){
		frm.set_value("rate", rate)
		refresh_field("rate")
	}
	 */
	if(frm.doc.duration != null){
		if(frm.doc.rate != null){
			frm.set_value("total_expense", frm.doc.duration*frm.doc.rate)
			refresh_field("total_expense")
		}
	}
}



frappe.ui.form.on('Equipment Contract', {
	refresh: function(frm) {
		calculate_hourly_rate(frm)
	},
	dur_unit: function(frm) {
		calculate_hourly_rate(frm)
	},
	duration: function(frm){
		calculate_hourly_rate(frm)
	},
	dur_unit_rate: function(frm){
		calculate_hourly_rate(frm)
	},
	validate: function(frm){
		if (new Date(frm.doc.date).getTime() < new Date(frm.doc.start_date).getTime()) {

			frm.set_value("date","")
			frappe.throw(__("End date should always be greater than start date."));
			validated = false;
		}else{
			calculate_hourly_rate(frm)
		}
	}
});
