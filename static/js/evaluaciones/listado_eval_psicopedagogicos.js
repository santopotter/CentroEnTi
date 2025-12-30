$(document).ready(function () {

    recuperar_establecimiento();
    $("#loading").hide();
    $("#miTablaPsicope").hide();

    $("#idestablecimiento").on("change", function () {
        const id = $(this).val();
        if (id) {
            recuperar_curso(id);
        } else {
            $("#idcurso").empty();
            $("#idcurso").append(`<option value="">-- Seleccione una opci髇 --</option>`);
        }
    });

    $("#form_listpsicopeda").on("submit", async function (e) {
        e.preventDefault();

        let formData = new FormData(document.querySelector("form"));
        let establecimiento = formData.get('idestablecimiento');
        let curso = formData.get('idcurso');

        let data = { establecimiento, curso };

        $.ajax({
            type: "POST",
            url: "/listado_eval_psicopeda",
            data: JSON.stringify(data),
            contentType: "application/json; charset=UTF-8",
            dataType: "json",
            beforeSend: function () {
                $("#loading").show();
            },
            success: function (data) {
    console.log("Respuesta del servidor:", data);

    $("#miTablaPsicope").show();
    $("#loading").hide();

let arreglopsicope = data.psicopeda;


    if (!Array.isArray(arreglopsicope)) {
        console.error("La respuesta no es un array:", arreglopsicope);
        arreglopsicope = [];
    }

    let mensaje = "ados:\n\n";
    arreglopsicope.forEach(item => {
        mensaje += `gestion: ${item.gestion}\n`;
        mensaje += `semestre: ${item.semestre}\n`;
        mensaje += `nombre_completo: ${item.nombre_completo}\n`;
        mensaje += `rut-dv : ${item.rutdv}\n`;
        mensaje += `piscoped_2025a: ${item.piscoped_2025a}\n`;
        mensaje += `piscoped_2025b: ${item.piscoped_2025b}\n`;
        mensaje += `piscopep_2025b: ${item.piscopep_2025b}\n`;
        mensaje += `piscopec_2025b: ${item.piscopec_2025b}\n`;
        mensaje += `piscopectda_2025a: ${item.piscopectda_2025a}\n`;
        mensaje += `piscopectda_2025b: ${item.piscopectda_2025b}\n`;
    });
                let titulos = ['Gesti髇','Semestre','Nombre Completo','Rutdv',
                    'Evaluaci贸n ED 2025 A','Evaluaci贸n ED 2025 B','Evaluaci贸n EP 2025 B',
                    'Evaluaci贸n EC 2025 B','Evaluaci贸n TDA 2025 A','Evaluaci贸n TDA 2025 B'];

                let campos = ['gestion','semestre','nombre_completo','rutdv',
                    'piscoped_2025a','piscoped_2025b','piscopep_2025b','piscopec_2025b',
                    'piscopectda_2025a','piscopectda_2025b'];

                if ($.fn.DataTable.isDataTable('#miTablaPsicope')) {
                    $('#miTablaPsicope').DataTable().clear().destroy();
                    $("#miTablaPsicope thead").empty();
                    $("#miTablaPsicope tbody").empty();
                }

                cargartabla_listadoevaluaciones(titulos, campos, arreglopsicope);

                if (data.totales) {
                    const totales = data.totales;
                    $("#miTablaPsicope tfoot").remove();
                    const totalColumnas = $("#miTablaPsicope thead th").length;

                    let filaTotales = '<tfoot><tr>';
                    filaTotales += '<td colspan="4"><strong>Totales</strong></td>';
                    filaTotales += `<td><strong>${totales.total_piscoped_2025a ?? 0}</strong></td>`;
                    filaTotales += `<td><strong>${totales.total_piscoped_2025b ?? 0}</strong></td>`;
                    filaTotales += `<td><strong>${totales.total_piscopep_2025b ?? 0}</strong></td>`;
                    filaTotales += `<td><strong>${totales.total_piscopec_2025b ?? 0}</strong></td>`;
                    filaTotales += `<td><strong>${totales.total_piscopectda_2025a ?? 0}</strong></td>`;
                    filaTotales += `<td><strong>${totales.total_piscopectda_2025b ?? 0}</strong></td>`;

                    for (let i = 10; i < totalColumnas; i++) {
                        filaTotales += "<td></td>";
                    }

                    filaTotales += "</tr></tfoot>";
                    $("#miTablaPsicope").append(filaTotales);
                }
            },
            error: function (jqXHR) {
                if (jqXHR.status === 401) {
                    alert("No existen Datos");
                } else {
                    alert("Error de red o servidor");
                }
                $("#loading").hide();
                $("#tablaEstudiantes").hide();
            }
        });
    });

    function recuperar_establecimiento() {
        $.ajax({
            type: "POST",
            url: "/nombre_establecimiento",
            data: JSON.stringify({}),
            contentType: "application/json; charset=UTF-8",
            dataType: "json",
            beforeSend: function () {
                $("#loading").removeClass("d-none");
            },
            success: function (data) {
                $("#loading").addClass("d-none");
                if (data.status === "ok") {
                    const lista = data.establecimiento;
                    $("#idestablecimiento").empty();
                    $("#idestablecimiento").append(`<option value="">-- Seleccione una opci贸n --</option>`);
                    lista.forEach(item => {
                        $("#idestablecimiento").append(`<option value="${item.id_establecimiento}">${item.nombre}</option>`);
                    });
                } else {
                    alert("Error no se obtuvo datos: " + data.mensaje);
                }
            },
            error: function (jqXHR) {
                if (jqXHR.status === 401) {
                    alert("Credenciales inv醠idas");
                } else {
                    alert("Error de red o servidor");
                }
            }
        });
    }

    function recuperar_curso(id_establecimiento) {
        $.ajax({
            type: "POST",
            url: "/nombre_curso",
            data: JSON.stringify({ id_establecimiento }),
            contentType: "application/json; charset=UTF-8",
            dataType: "json",
            beforeSend: function () {
                $("#loading").removeClass("d-none");
            },
            success: function (data) {
                $("#loading").addClass("d-none");
                $("#idcurso").empty();
                $("#idcurso").append(`<option value="">-- Seleccione una opci贸n --</option>`);

                if (data.status === "ok") {
                    const lista = data.cursos;
                    lista.forEach(item => {
                        $("#idcurso").append(`<option value="${item.sigla}">${item.sigla}</option>`);
                    });
                } else {
                    alert("Error no se obtuvo cursos: " + data.mensaje);
                }
            },
            error: function (jqXHR) {
                if (jqXHR.status === 401) {
                    alert("Credenciales inv醠idas");
                } else {
                    alert("Error de red o servidor");
                }
            }
        });
    }

});
