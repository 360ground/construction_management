// Copyright (c) 2017, Zoorya Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on('Construction Project', {
	refresh: function(frm) {

	}
});


frappe.ui.form.on("Construction Project", {
  expected_start_date: function(frm) {
  var expected_start_date = frm.doc.expected_start_date;
  var expected_end_date = frm.doc.expected_end_date;
	console.log("Here");
    if((typeof expected_start_date !== 'undefined') && (typeof expected_end_date !== 'undefined')) {
      	var start = new Date(expected_start_date.replace( /(\d{2})-(\d{2})-(\d{4})/, "$2/$1/$3"));
		var end =  new Date(expected_end_date.replace( /(\d{2})-(\d{2})-(\d{4})/, "$2/$1/$3"));
		var time_diff = Math.abs(end.getTime() - start.getTime());
		var contract_duration = Math.ceil(time_diff / (1000 * 3600 * 24)); 
      	frm.set_value('contract_duration',  contract_duration);
      	refresh_field('contract_duration');
    }
  }
});

frappe.ui.form.on("Construction Project", {
  expected_end_date: function(frm) {
  var expected_start_date = frm.doc.expected_start_date;
  var expected_end_date = frm.doc.expected_end_date;
	console.log("Here");
    if((typeof expected_start_date !== 'undefined') && (typeof expected_end_date !== 'undefined')) {
      	var start = new Date(expected_start_date.replace( /(\d{2})-(\d{2})-(\d{4})/, "$2/$1/$3"));
		var end =  new Date(expected_end_date.replace( /(\d{2})-(\d{2})-(\d{4})/, "$2/$1/$3"));
		var time_diff = Math.abs(end.getTime() - start.getTime());
		var contract_duration = Math.ceil(time_diff / (1000 * 3600 * 24)); 
      	frm.set_value('contract_duration',  contract_duration);
      	refresh_field('contract_duration');
    }
  }
});

