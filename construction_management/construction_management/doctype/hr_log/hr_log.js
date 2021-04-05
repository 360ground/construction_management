// Copyright (c) 2018, Zoorya Technologies and contributors
// For license information, please see license.txt

var filterdesignation = [];

function setFilter(frm) {
  console.log("trying")

  frm.set_query("activity", "manpower", function () {
    return {
      filters: {
        project:  cur_frm.doc.project||"_"
      }
    }
  });

  frappe.call({
    method: "frappe.client.get_list",
    args: {
      doctype: "Human Resource Request",
      fields: ["designation","name"],
      filters: {
        project: frm.doc.project || "",
      },
    },
    callback: function (data) {
      if (data) {
        filterdesignation = data.message.map(v => v.designation)
        frm.set_query("role", "manpower", function () {
          return {
            filters: {
              designation_name: ["in", ["_", ...filterdesignation]]
            }
          }
        });
      }
    },
  });
  
}


frappe.ui.form.on('HR Log', {
  refresh: function (frm) {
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

frappe.ui.form.on('HR Log', 'onload', function (frm) {
  
  setFilter(frm)
  frm.set_query("role", "manpower", function (doc) {
    return {
      filters: {
        designation_name: ["in", ["_"]]
      }
    }
  });

  frm.set_query("activity", "manpower", function (doc) {
    return {
      filters: {
        project: "_"
      }
    }
  });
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



