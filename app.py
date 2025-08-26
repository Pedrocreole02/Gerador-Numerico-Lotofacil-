import os
import random
from itertools import combinations
from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "default_secret_key_for_development")


def validate_group_constraints(numbers, group_constraints):
    """Validate if the selected numbers meet group constraints"""
    groups = {
        1: list(range(1, 6)),  # 01-05
        2: list(range(6, 11)),  # 06-10
        3: list(range(11, 16)),  # 11-15
        4: list(range(16, 21)),  # 16-20
        5: list(range(21, 26))  # 21-25
    }

    for group_id, group_numbers in groups.items():
        count = len([n for n in numbers if n in group_numbers])
        min_val = group_constraints[group_id]['min']
        max_val = group_constraints[group_id]['max']

        if count < min_val or count > max_val:
            return False

    return True


def validate_parity_constraint(numbers, even_count):
    """Validate if the numbers meet even/odd constraints"""
    actual_even = len([n for n in numbers if n % 2 == 0])
    return actual_even == even_count


def generate_sequences(available_numbers, group_constraints, even_count, max_sequences=10):
    """Generate valid sequences of 15 numbers"""
    valid_sequences = []
    attempts = 0
    max_attempts = 10000

    while len(valid_sequences) < max_sequences and attempts < max_attempts:
        attempts += 1

        # Generate random combination of 15 numbers
        if len(available_numbers) < 15:
            break

        sequence = random.sample(available_numbers, 15)

        # Validate constraints
        if (validate_group_constraints(sequence, group_constraints) and
                validate_parity_constraint(sequence, even_count)):

            sequence.sort()
            if sequence not in valid_sequences:
                valid_sequences.append(sequence)

    return valid_sequences


@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        try:
            data = request.get_json()

            # Parse group constraints
            group_constraints = {}
            for i in range(1, 6):
                group_constraints[i] = {
                    'min': int(data[f'group{i}_min']),
                    'max': int(data[f'group{i}_max'])
                }

            # Parse even/odd constraint
            even_count = int(data['even_count'])

            # Parse number of sequences to generate
            max_sequences = int(data.get('max_sequences', 10))

            # Parse available numbers
            available_numbers = [int(n) for n in data['available_numbers']]

            # Validate constraints
            if len(available_numbers) < 15:
                return jsonify({'error': 'Você precisa selecionar pelo menos 15 dezenas disponíveis.'})

            if even_count < 0 or even_count > 15:
                return jsonify({'error': 'Quantidade de dezenas pares deve estar entre 0 e 15.'})

            if max_sequences < 1 or max_sequences > 50:
                return jsonify({'error': 'Quantidade de combinações deve estar entre 1 e 50.'})

            # Validate group constraints
            for i in range(1, 6):
                if group_constraints[i]['min'] > group_constraints[i]['max']:
                    return jsonify({'error': f'Mínimo não pode ser maior que máximo no grupo {i}.'})
                if group_constraints[i]['max'] > 5:
                    return jsonify({'error': f'Máximo não pode ser maior que 5 no grupo {i}.'})

            # Generate sequences
            sequences = generate_sequences(available_numbers, group_constraints, even_count, max_sequences)

            if not sequences:
                return jsonify({
                                   'error': 'Não foi possível gerar sequências com os critérios especificados. Tente ajustar os parâmetros.'})

            # Format sequences for display
            formatted_sequences = []
            for seq in sequences:
                formatted_sequences.append([f"{n:02d}" for n in seq])

            return jsonify({'sequences': formatted_sequences})

        except Exception as e:
            return jsonify({'error': f'Erro no processamento: {str(e)}'})

    return render_template_string(HTML_TEMPLATE)


HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Gerador de Sequências de Dezenas</title>
    <link href="https://cdn.replit.com/agent/bootstrap-agent-dark-theme.min.css" rel="stylesheet">
    <style>
        .number-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(60px, 1fr));
            gap: 8px;
            margin-bottom: 15px;
        }

        .number-checkbox {
            text-align: center;
            font-size: 0.85em;
        }

        .number-checkbox input {
            margin-right: 3px;
            transform: scale(0.8);
        }

        .group-section {
            border: 1px solid var(--bs-border-color);
            border-radius: 8px;
            padding: 12px;
            margin-bottom: 12px;
        }

        .group-card {
            border-radius: 8px;
            padding: 15px;
            margin-bottom: 15px;
        }

        .group-card-primary {
            background: linear-gradient(135deg, rgba(13, 110, 253, 0.1), rgba(13, 110, 253, 0.05));
            border: 1px solid rgba(13, 110, 253, 0.2);
        }

        .group-card-secondary {
            background: linear-gradient(135deg, rgba(108, 117, 125, 0.1), rgba(108, 117, 125, 0.05));
            border: 1px solid rgba(108, 117, 125, 0.2);
        }

        /* Responsive input sizing */
        .form-control-compact {
            padding: 0.25rem 0.5rem;
            font-size: 0.85rem;
            height: auto;
        }

        .form-label-compact {
            font-size: 0.85rem;
            margin-bottom: 0.25rem;
        }

        /* Mobile responsiveness */
        @media (max-width: 768px) {
            .group-card {
                padding: 10px;
                margin-bottom: 10px;
            }

            .number-grid {
                grid-template-columns: repeat(5, 1fr);
                gap: 6px;
            }

            .number-checkbox {
                font-size: 0.75em;
            }
        }

        @media (max-width: 576px) {
            .container {
                padding: 10px;
            }

            .group-card {
                padding: 8px;
            }

            h1 {
                font-size: 1.5rem;
            }

            h4 {
                font-size: 1.1rem;
            }

            h5 {
                font-size: 1rem;
            }
        }

        .sequence-result {
            background-color: var(--bs-secondary-bg);
            border-radius: 8px;
            padding: 15px;
            margin-bottom: 10px;
            font-family: monospace;
            font-size: 1.1em;
        }

        .error-message {
            color: var(--bs-danger);
            margin-top: 10px;
        }

        .loading {
            display: none;
        }

        .last-result-numbers {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(60px, 1fr));
            gap: 8px;
            margin-top: 12px;
        }

        .scroll-message {
            position: fixed;
            top: 20px;
            left: 50%;
            transform: translateX(-50%);
            background-color: var(--bs-success);
            color: white;
            padding: 15px 30px;
            border-radius: 8px;
            font-size: 1.1em;
            font-weight: bold;
            z-index: 1000;
            box-shadow: 0 4px 8px rgba(0,0,0,0.3);
            display: none;
            animation: slideDown 0.5s ease-out;
        }

        @keyframes slideDown {
            from {
                opacity: 0;
                transform: translateX(-50%) translateY(-20px);
            }
            to {
                opacity: 1;
                transform: translateX(-50%) translateY(0);
            }
        }
    </style>
</head>
<body>
    <div class="container mt-4">
        <h1 class="text-center mb-4">Gerador de Sequências de Dezenas</h1>

        <form id="sequenceForm">
            <!-- Group Constraints -->
            <div class="group-section">
                <h4>Critérios por Grupos</h4>
                <p class="text-muted">Defina quantas dezenas de cada grupo devem aparecer nas sequências:</p>

                <div class="row">
                    <div class="col-lg-4 col-md-6 mb-3">
                        <div class="group-card group-card-primary text-center">
                            <h5 class="mb-2">Grupo 01-05</h5>
                            <div class="mb-2">
                                <label class="form-label-compact">Mínimo:</label>
                                <input type="number" class="form-control form-control-compact text-center" id="group1_min" min="0" max="5" value="1">
                            </div>
                            <div>
                                <label class="form-label-compact">Máximo:</label>
                                <input type="number" class="form-control form-control-compact text-center" id="group1_max" min="0" max="5" value="5">
                            </div>
                        </div>
                    </div>

                    <div class="col-lg-4 col-md-6 mb-3">
                        <div class="group-card group-card-secondary text-center">
                            <h5 class="mb-2">Grupo 06-10</h5>
                            <div class="mb-2">
                                <label class="form-label-compact">Mínimo:</label>
                                <input type="number" class="form-control form-control-compact text-center" id="group2_min" min="0" max="5" value="1">
                            </div>
                            <div>
                                <label class="form-label-compact">Máximo:</label>
                                <input type="number" class="form-control form-control-compact text-center" id="group2_max" min="0" max="5" value="5">
                            </div>
                        </div>
                    </div>

                    <div class="col-lg-4 col-md-6 mb-3">
                        <div class="group-card group-card-primary text-center">
                            <h5 class="mb-2">Grupo 11-15</h5>
                            <div class="mb-2">
                                <label class="form-label-compact">Mínimo:</label>
                                <input type="number" class="form-control form-control-compact text-center" id="group3_min" min="0" max="5" value="1">
                            </div>
                            <div>
                                <label class="form-label-compact">Máximo:</label>
                                <input type="number" class="form-control form-control-compact text-center" id="group3_max" min="0" max="5" value="5">
                            </div>
                        </div>
                    </div>
                </div>

                <div class="row justify-content-center">
                    <div class="col-lg-4 col-md-6 mb-3">
                        <div class="group-card group-card-secondary text-center">
                            <h5 class="mb-2">Grupo 16-20</h5>
                            <div class="mb-2">
                                <label class="form-label-compact">Mínimo:</label>
                                <input type="number" class="form-control form-control-compact text-center" id="group4_min" min="0" max="5" value="1">
                            </div>
                            <div>
                                <label class="form-label-compact">Máximo:</label>
                                <input type="number" class="form-control form-control-compact text-center" id="group4_max" min="0" max="5" value="5">
                            </div>
                        </div>
                    </div>

                    <div class="col-lg-4 col-md-6 mb-3">
                        <div class="group-card group-card-primary text-center">
                            <h5 class="mb-2">Grupo 21-25</h5>
                            <div class="mb-2">
                                <label class="form-label-compact">Mínimo:</label>
                                <input type="number" class="form-control form-control-compact text-center" id="group5_min" min="0" max="5" value="1">
                            </div>
                            <div>
                                <label class="form-label-compact">Máximo:</label>
                                <input type="number" class="form-control form-control-compact text-center" id="group5_max" min="0" max="5" value="5">
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Even/Odd Constraint -->
            <div class="group-section">
                <h4>Critério de Paridade</h4>
                <div class="row">
                    <div class="col-md-6">
                        <label for="even_count" class="form-label-compact">Quantidade de Dezenas Pares:</label>
                        <input type="number" class="form-control form-control-compact" id="even_count" min="0" max="15" value="7">
                    </div>
                    <div class="col-md-6">
                        <label class="form-label-compact">Quantidade de Dezenas Ímpares:</label>
                        <input type="number" class="form-control form-control-compact" id="odd_count" readonly value="8">
                    </div>
                </div>
            </div>

            <!-- Number Selection -->
            <div class="group-section">
                <h4>Dezenas Disponíveis para Geração</h4>
                <p class="text-muted">Selecione as dezenas que podem ser usadas:</p>

                <div class="mb-3">
                    <button type="button" class="btn btn-outline-primary btn-sm" onclick="selectAll()">Selecionar Todas</button>
                    <button type="button" class="btn btn-outline-secondary btn-sm" onclick="deselectAll()">Deselecionar Todas</button>
                </div>

                <div class="number-grid" id="numberGrid">
                    <!-- Numbers will be generated by JavaScript -->
                </div>
            </div>

            <!-- Last Result Exclusion -->
            <div class="group-section">
                <h4>Exclusão baseada no Último Resultado</h4>
                <p class="text-muted">Cole o último resultado e selecione quais dezenas devem ser excluídas:</p>

                <div class="mb-3">
                    <label for="lastResult" class="form-label-compact">Último Resultado (15 dezenas):</label>
                    <textarea class="form-control form-control-compact" id="lastResult" rows="2" 
                              placeholder="Cole aqui o último resultado (ex: 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15)"></textarea>
                </div>

                <div class="last-result-numbers" id="lastResultNumbers">
                    <!-- Last result numbers will appear here -->
                </div>
            </div>

            <!-- Number of Sequences and Generate Button -->
            <div class="group-section">
                <div class="row justify-content-center">
                    <div class="col-md-6 col-lg-4">
                        <label for="max_sequences" class="form-label-compact">Quantidade de Combinações a Gerar:</label>
                        <input type="number" class="form-control form-control-compact" id="max_sequences" min="1" max="50" value="10">
                        <small class="text-muted">Máximo: 50 combinações</small>
                    </div>
                </div>
            </div>

            <!-- Generate Button -->
            <div class="text-center mb-4">
                <button type="submit" class="btn btn-primary btn-lg">Gerar Sequências</button>
                <div class="loading">
                    <div class="spinner-border text-primary" role="status">
                        <span class="visually-hidden">Gerando...</span>
                    </div>
                </div>
            </div>
        </form>

        <!-- Results -->
        <div id="results"></div>

        <!-- Scroll Message -->
        <div id="scrollMessage" class="scroll-message">
            Role a tela para ver os números gerados
        </div>
    </div>

    <script>
        // Initialize number grid
        function initializeNumberGrid() {
            const grid = document.getElementById('numberGrid');
            for (let i = 1; i <= 25; i++) {
                const div = document.createElement('div');
                div.className = 'number-checkbox';
                div.innerHTML = `
                    <input type="checkbox" id="num${i}" value="${i}" checked>
                    <label for="num${i}">${i.toString().padStart(2, '0')}</label>
                `;
                grid.appendChild(div);
            }
        }

        function selectAll() {
            const checkboxes = document.querySelectorAll('#numberGrid input[type="checkbox"]');
            checkboxes.forEach(cb => cb.checked = true);
        }

        function deselectAll() {
            const checkboxes = document.querySelectorAll('#numberGrid input[type="checkbox"]');
            checkboxes.forEach(cb => cb.checked = false);
        }

        // Update odd count when even count changes
        document.getElementById('even_count').addEventListener('input', function() {
            const evenCount = parseInt(this.value) || 0;
            const oddCount = 15 - evenCount;
            document.getElementById('odd_count').value = oddCount;
        });

        // Parse last result
        document.getElementById('lastResult').addEventListener('input', function() {
            const text = this.value;
            const numbers = text.match(/\b\d{1,2}\b/g);
            const container = document.getElementById('lastResultNumbers');
            container.innerHTML = '';

            if (numbers && numbers.length > 0) {
                const validNumbers = numbers
                    .map(n => parseInt(n))
                    .filter(n => n >= 1 && n <= 25)
                    .slice(0, 15);

                validNumbers.forEach(num => {
                    const div = document.createElement('div');
                    div.className = 'number-checkbox';
                    div.innerHTML = `
                        <input type="checkbox" id="exclude${num}" value="${num}">
                        <label for="exclude${num}">${num.toString().padStart(2, '0')}</label>
                    `;
                    container.appendChild(div);
                });
            }
        });

        // Form submission
        document.getElementById('sequenceForm').addEventListener('submit', function(e) {
            e.preventDefault();

            // Show loading
            document.querySelector('.loading').style.display = 'block';
            document.querySelector('button[type="submit"]').disabled = true;

            // Collect form data
            const formData = {
                group1_min: document.getElementById('group1_min').value,
                group1_max: document.getElementById('group1_max').value,
                group2_min: document.getElementById('group2_min').value,
                group2_max: document.getElementById('group2_max').value,
                group3_min: document.getElementById('group3_min').value,
                group3_max: document.getElementById('group3_max').value,
                group4_min: document.getElementById('group4_min').value,
                group4_max: document.getElementById('group4_max').value,
                group5_min: document.getElementById('group5_min').value,
                group5_max: document.getElementById('group5_max').value,
                even_count: document.getElementById('even_count').value,
                max_sequences: document.getElementById('max_sequences').value,
                available_numbers: []
            };

            // Get selected available numbers
            const availableCheckboxes = document.querySelectorAll('#numberGrid input[type="checkbox"]:checked');
            availableCheckboxes.forEach(cb => {
                formData.available_numbers.push(cb.value);
            });

            // Remove excluded numbers from last result
            const excludedCheckboxes = document.querySelectorAll('#lastResultNumbers input[type="checkbox"]:checked');
            const excludedNumbers = Array.from(excludedCheckboxes).map(cb => cb.value);

            formData.available_numbers = formData.available_numbers.filter(num => 
                !excludedNumbers.includes(num)
            );

            // Send request
            fetch('/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(formData)
            })
            .then(response => response.json())
            .then(data => {
                document.querySelector('.loading').style.display = 'none';
                document.querySelector('button[type="submit"]').disabled = false;

                const resultsDiv = document.getElementById('results');

                if (data.error) {
                    resultsDiv.innerHTML = `<div class="alert alert-danger">${data.error}</div>`;
                } else {
                    let html = '<h3>Sequências Geradas:</h3>';
                    data.sequences.forEach((sequence, index) => {
                        html += `<div class="sequence-result">
                            <strong>Sequência ${index + 1}:</strong> ${sequence.join(' ')}
                        </div>`;
                    });
                    resultsDiv.innerHTML = html;

                    // Show scroll message and auto-scroll to results
                    showScrollMessage();
                    scrollToResults();
                }
            })
            .catch(error => {
                document.querySelector('.loading').style.display = 'none';
                document.querySelector('button[type="submit"]').disabled = false;
                document.getElementById('results').innerHTML = 
                    `<div class="alert alert-danger">Erro: ${error.message}</div>`;
            });
        });

        // Show scroll message function
        function showScrollMessage() {
            const message = document.getElementById('scrollMessage');
            message.style.display = 'block';

            // Hide after 5 seconds
            setTimeout(() => {
                message.style.display = 'none';
            }, 5000);
        }

        // Auto-scroll to results function
        function scrollToResults() {
            const resultsDiv = document.getElementById('results');
            if (resultsDiv) {
                setTimeout(() => {
                    resultsDiv.scrollIntoView({ 
                        behavior: 'smooth', 
                        block: 'start' 
                    });
                }, 500); // Small delay to ensure content is rendered
            }
        }

        // Initialize on page load
        document.addEventListener('DOMContentLoaded', function() {
            initializeNumberGrid();
        });
    </script>
</body>
</html>
'''

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
