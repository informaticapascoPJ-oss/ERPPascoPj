$(function() {
    // Verificar si la variable con los datos de Django existe
    if (typeof AUDIENCIAS_CHART_DATA === 'undefined' || !AUDIENCIAS_CHART_DATA.labels || AUDIENCIAS_CHART_DATA.labels.length === 0) {
        console.error("No se encontraron datos para el gráfico de audiencias.");
        // Opcional: mostrar un mensaje de error en el div del gráfico
        $('#demo-bar-chart').html('<p class="text-center text-danger">No hay datos disponibles para el gráfico.</p>');
        return;
    }
    
    var options;

    // ELIMINAMOS EL DATA ESTATICO y usamos la variable inyectada
    var data = {
        labels: AUDIENCIAS_CHART_DATA.labels, // Días del mes (1, 2, 3, ...)
        series: AUDIENCIAS_CHART_DATA.series  // Series de cada juzgado
    };

    // ... (line chart y area chart, si los mantienes) ...

    // bar chart (AHORA DINÁMICO)
    options = {
        height: "400px", // Aumentamos la altura para acomodar múltiples barras
        axisX: {
            showGrid: false,
            // Etiqueta más limpia para los días
            labelInterpolationFnc: function(value) {
                return 'Día ' + value; 
            }
        },
        // Opciones adicionales para gráficos de barras múltiples
        stackBars: false, // Puedes poner true si quieres barras apiladas
        seriesBarDistance: 10
    };

    new Chartist.Bar('#demo-bar-chart', data, options);
    
    // ... (el resto de tus charts si los mantienes) ...

    // Añadir un listener para mostrar el nombre del juzgado en el tooltip (opcional)
    // Este código depende de si tu plantilla ya incluye lógica de tooltips
    var $chart = $('#demo-bar-chart');
    $chart.on('draw', function(data) {
        if(data.type === 'bar') {
            data.element.attr({
                'ct:series-name': data.series.name
            });
        }
    });

});