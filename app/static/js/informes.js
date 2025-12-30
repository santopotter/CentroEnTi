
$(document).ready(function () {
  $.ajax({
    type: "POST",
    url: "/informes/filtrar_cursos",
    data: JSON.stringify({ id_establecimiento: $("#idestablecimiento").val() }),
    contentType: "application/json; charset=UTF-8",
    success: function (data) {
      let select = $("#idcurso");
      select.empty();
      data.cursos.forEach(curso => {
        select.append(`<option value="${curso.idcurso}">${curso.nombre}</option>`);
      });
    }
  });

  // Al cambiar establecimiento, cargar cursos
  $("#idestablecimiento").on("change", function () {
    let id = $(this).val();
    $.ajax({
      type: "POST",
      url: "/informes/filtrar_cursos",
      data: JSON.stringify({ id_establecimiento: id }),
      contentType: "application/json; charset=UTF-8",
      success: function (data) {
        let select = $("#idcurso");
        select.empty();
        data.cursos.forEach(curso => {
          select.append(`<option value="${curso.idcurso}">${curso.nombre}</option>`);
        });
        $("#idcurso").trigger("change");
      }
    });
  });

  // Al cambiar curso, cargar estudiantes
  $("#idcurso").on("change", function () {
    let id = $(this).val();
    $.ajax({
      type: "POST",
      url: "/informes/filtrar_estudiantes",
      data: JSON.stringify({ idcurso: id }),
      contentType: "application/json; charset=UTF-8",
      success: function (data) {
        let select = $("#rutdv");
        select.empty();
        data.estudiantes.forEach(est => {
          select.append(`<option value="${est.rutdv}">${est.nombre_completo}</option>`);
        });
      }
    });
  });

  // Al iniciar, disparar carga si ya hay valor
  if ($("#idestablecimiento").val()) {
    $("#idestablecimiento").trigger("change");
  }
});
