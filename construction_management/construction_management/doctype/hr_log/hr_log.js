// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt


function setFilter(frm) {
  console.log("trying")
  $.each(frm.doc.manpower, function (i, d) {
    frm.doc.manpower[i].role.get_query = function () {
      return {
        filters: {
          parent: frm.doc.project
        }
      }
    }
  })
}


frappe.ui.form.on('HR Log', {
	refresh: function(frm) {

  },
  project: function (frm) {
    setFilter(frm)
  },
  manpower: function (frm) {
    setFilter(frm)
  }
});

// frappe.ui.form.on("HR Log Entry", "manpower", function(frm) {
//     frm.set_query("role", function() {
//     	var project = frm.doc.project;
//     	console.log("project : "+project);
//         return {
//             "filters": {
//                 "parent": project
//             }
//         };
//     });
// });

frappe.ui.form.on('HR Log', 'onload', function(frm){
    frm.set_value("date", frappe.datetime.add_days(frappe.datetime.nowdate(), 0));
})


/**

frappe.ui.form.on("HR Log Entry", {
  role: function(frm) {
  var project = frm.doc.project;

    if(typeof project !== 'undefined') {
      frm.set_query("role", function() {
    	var project = frm.doc.project;
    	console.log("project : "+project);
        return {
            "filters": {
                "parent": project
            }
        };
    	});
    }
  }
});




 */



