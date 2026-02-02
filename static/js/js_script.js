    document.addEventListener('DOMContentLoaded', function() {
        var today = new Date().toISOString().split('T')[0];
        document.getElementById('appointment_date').setAttribute('min', today);


        document.getElementById('masterSelect').addEventListener('change', function() {
            document.getElementById('appointmentForm').action = '/choose_a_service/';
            document.getElementById('appointmentForm').submit();
        });

        document.getElementById('appointment_date').addEventListener('change', function() {
            document.getElementById('appointmentForm').action = '/choose_a_service/';
            document.getElementById('appointmentForm').submit();
        });

        document.getElementById('serviceSelect').addEventListener('change', function() {
            var selectedOption = this.options[this.selectedIndex];
            var price = selectedOption.getAttribute('data-price');
            var description = selectedOption.getAttribute('data-description');

            if (selectedOption.value !== '') {
                document.getElementById('serviceInfo').style.display = 'block';
                document.getElementById('serviceDescription').innerHTML = '<p><strong>Описание:</strong> ' + description + '</p>';
                if (price) {
                    document.getElementById('servicePrice').innerHTML = price + ' руб.';
                }
            } else {
                document.getElementById('serviceInfo').style.display = 'none';
            }

            document.getElementById('appointmentForm').action = '/choose_a_service/';
            document.getElementById('appointmentForm').submit();
        });

        var serviceSelect = document.getElementById('serviceSelect');
        if (serviceSelect.value !== '') {
            var selectedOption = serviceSelect.options[serviceSelect.selectedIndex];
            var price = selectedOption.getAttribute('data-price');
            var description = selectedOption.getAttribute('data-description');

            if (price && description) {
                document.getElementById('serviceInfo').style.display = 'block';
                document.getElementById('serviceDescription').innerHTML = '<p><strong>Описание:</strong> ' + description + '</p>';
                document.getElementById('servicePrice').innerHTML = price + ' руб.';
            }
        }
    });