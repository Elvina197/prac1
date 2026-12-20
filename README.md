# Практическая работа №1 (Вариант Б)
**Студент:** Эльвина, № 16
**Индивидуальные числа (N=16):**
- Qж = 104 м³/сут
- W = 68 %
- Рпл = 22.5 МПа
- Рзаб = 20.4 МПа
- J_norm = 5.5

## Таблица требований
| № | Вход / Условие | Формула / Проверка | Результат |
|---|---|---|---|
| 1 | q_liq, w_pct, p_res, p_bhp | Проверка диапазонов: q_liq 0..1000, w_pct 0..100, p_res 5..60, p_bhp 1..60 | True/False |
| 2 | q_liq, p_res, p_bhp | dP = p_res - p_bhp; если dP <= 0, J = 0, иначе J = q_liq / dP | (dP, J) |
| 3 | dP, W, J, J_norm | dP < 0 → BLOWOUT; dP <= 0.5 → IDLE; W >= 85 → WATERED; J < J_norm → CLOGGED; иначе NORMAL | Код состояния |
| 4 | status_code | match-case: перевод кода в текст для диспетчера | Текст команды |

## Блок-схема алгоритма
```mermaid
flowchart TD
    Start([Вход: Qж, W, Рпл, Рзаб]) --> CalcDP[Депрессия: dP = Рпл - Рзаб]
    CalcDP --> CheckDP{dP > 0?}
    CheckDP -- Нет --> SetJZero[J = 0.0]
    CheckDP -- Да --> Calc[Производительность: J = Qж / dP]
    SetJZero --> Diag1{dP < 0?}
    Calc --> Diag1
    Diag1 -- Да --> CodeBlow[Код: BLOWOUT]
    Diag1 -- Нет --> Diag2{dP <= 0.5?}
    Diag2 -- Да --> CodeIdle[Код: IDLE]
    Diag2 -- Нет --> Diag3{W >= 85%?}
    Diag3 -- Да --> CodeWat[Код: WATERED]
    Diag3 -- Нет --> Diag4{J < J_norm?}
    Diag4 -- Да --> CodeClog[Код: CLOGGED]
    Diag4 -- Нет --> CodeNorm[Код: NORMAL]
    CodeBlow --> End([Вывод кода и директивы диспетчеру])
    CodeIdle --> End
    CodeWat --> End
    CodeClog --> End
    CodeNorm --> End
```