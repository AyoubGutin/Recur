BEGIN TRANSACTION;

/* Learner Records */
INSERT INTO learner (learner_id, created_at) VALUES ('00000000-0000-0000-0000-000000000001', '2026-12-01T09:00:00+00:00');
INSERT INTO learner (learner_id, created_at) VALUES ('00000000-0000-0000-0000-000000000002', '2026-12-01T09:05:00+00:00');

/* Course Records */
INSERT INTO course (course_id, name, description) VALUES ('00000000-0000-0000-0000-000000000101', 'Programming Foundations', 'Develop computational reasoning by tracing changes in state, evaluating conditions and combining operations to solve problems.');

/* Task Records */
INSERT INTO task (task_id ,type, name, description) VALUES ('00000000-0000-0000-0000-000000000301', 'lesson',  'Changing Values', 'Understand how operations change a stored value.');
INSERT INTO task (task_id, type, name, description) VALUES ('00000000-0000-0000-0000-000000000302', 'review', 'Revisiting changing values', 'Practise tracing successive updates.');
INSERT INTO task (task_id, type, name, description) VALUES ('00000000-0000-0000-0000-000000000303', 'quick_review', 'Changing values refresher', 'Recall how updates affect state.');
INSERT INTO task (task_id, type, name, description) VALUES ('00000000-0000-0000-0000-000000000304', 'lesson', 'Evaluating conditions', 'Determine whether a condition is satisfied.');
INSERT INTO task (task_id, type, name, description) VALUES ('00000000-0000-0000-0000-000000000305', 'review', 'Revisiting conditions', 'Practise comparisons and boundaries.');
INSERT INTO task (task_id, type, name, description) VALUES ('00000000-0000-0000-0000-000000000306', 'quick_review', 'Conditions refresher', 'Recall comparison behaviour.');
INSERT INTO task (task_id, type, name, description) VALUES ('00000000-0000-0000-0000-000000000307', 'lesson', 'Building running totals', 'Accumulate values across repeated operations.');
INSERT INTO task (task_id, type, name, description) VALUES ('00000000-0000-0000-0000-000000000308', 'review', 'Revisiting running totals', 'Practise accumulation and initialisation.');
INSERT INTO task (task_id, type, name, description) VALUES ('00000000-0000-0000-0000-000000000309', 'quick_review', 'Running totals refresher', 'Recall how accumulated values change.');
INSERT INTO task (task_id, type, name, description) VALUES ('00000000-0000-0000-0000-000000000310', 'lesson', 'Conditional updates', 'Change a value only when a condition holds.');
INSERT INTO task (task_id, type, name, description) VALUES ('00000000-0000-0000-0000-000000000311', 'review', 'Revisiting conditional updates', 'Practise tracing conditional changes.');
INSERT INTO task (task_id, type, name, description) VALUES ('00000000-0000-0000-0000-000000000312', 'quick_review', 'Conditional updates refresher', 'Recall when updates occur.');
INSERT INTO task (task_id, type, name, description) VALUES ('00000000-0000-0000-0000-000000000313', 'lesson', 'Summing selected values', 'Combine conditions and accumulation.');
INSERT INTO task (task_id, type, name, description) VALUES ('00000000-0000-0000-0000-000000000314', 'review', 'Revisiting selective accumulation', 'Practise filtering values before accumulation.');
INSERT INTO task (task_id, type, name, description) VALUES ('00000000-0000-0000-0000-000000000315', 'quick_review', 'Selective accumulation refresher', 'Recall how qualifying values contribute to a total.');



/* Enrollment Records */
INSERT INTO enrollment (learner_id, course_id, enrolled_at, diagnostic_completed) VALUES ('00000000-0000-0000-0000-000000000001', '00000000-0000-0000-0000-000000000101', '2026-12-01T09:01:00+00:00', 0);
INSERT INTO enrollment (learner_id, course_id, enrolled_at, diagnostic_completed) VALUES ('00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000101','2026-12-01T09:06:00+00:00', 0);

/* Concept */ 
INSERT INTO concept (concept_id, course_id, name, description) VALUES ('00000000-0000-0000-0000-000000000201', '00000000-0000-0000-0000-000000000101', 'Tracing value updates', 'Determine a stored value after successive changes.');
INSERT INTO concept (concept_id, course_id, name, description) VALUES ('00000000-0000-0000-0000-000000000202', '00000000-0000-0000-0000-000000000101', 'Evaluating comparisons', 'Determine whether a comparison is true or false.');
INSERT INTO concept (concept_id, course_id, name, description) VALUES ('00000000-0000-0000-0000-000000000203', '00000000-0000-0000-0000-000000000101', 'Accumulating values', 'Calculate a running total across a sequence of values.');
INSERT INTO concept (concept_id, course_id, name, description) VALUES ('00000000-0000-0000-0000-000000000204', '00000000-0000-0000-0000-000000000101', 'Applying conditional updates', 'Determine whether a condition causes a stored value to change.');
INSERT INTO concept (concept_id, course_id, name, description) VALUES ('00000000-0000-0000-0000-000000000205', '00000000-0000-0000-0000-000000000101', 'Accumulating selected values', 'Calculate a running total using only values satisfying a condition.');

/* Concept Hierarchy */
INSERT INTO concept_hierarchy (concept_id, prereq_concept_id, strength) VALUES ('00000000-0000-0000-0000-000000000203', '00000000-0000-0000-0000-000000000201', 0.90);
INSERT INTO concept_hierarchy (concept_id, prereq_concept_id, strength) VALUES ('00000000-0000-0000-0000-000000000204', '00000000-0000-0000-0000-000000000201', 0.80);
INSERT INTO concept_hierarchy (concept_id, prereq_concept_id, strength) VALUES ('00000000-0000-0000-0000-000000000204', '00000000-0000-0000-0000-000000000202', 0.60);
INSERT INTO concept_hierarchy (concept_id, prereq_concept_id, strength) VALUES ('00000000-0000-0000-0000-000000000205', '00000000-0000-0000-0000-000000000203', 0.85);
INSERT INTO concept_hierarchy (concept_id, prereq_concept_id, strength) VALUES ('00000000-0000-0000-0000-000000000205', '00000000-0000-0000-0000-000000000204', 0.75);

INSERT INTO bkt_params (bkt_id, concept_id, model_version, p_initial, p_transit, p_slip, p_guess, extra_params) VALUES ('00000000-0000-0000-0000-000000000401', '00000000-0000-0000-0000-000000000201', 'Version 1', 0.20, 0.10, 0.10, 0.20, NULL);
INSERT INTO bkt_params (bkt_id, concept_id, model_version, p_initial, p_transit, p_slip, p_guess, extra_params) VALUES ('00000000-0000-0000-0000-000000000402', '00000000-0000-0000-0000-000000000202', 'Version 1', 0.20, 0.10, 0.10, 0.20, NULL);
INSERT INTO bkt_params (bkt_id, concept_id, model_version, p_initial, p_transit, p_slip, p_guess, extra_params) VALUES ('00000000-0000-0000-0000-000000000403', '00000000-0000-0000-0000-000000000203', 'Version 1', 0.20, 0.10, 0.10, 0.20, NULL);
INSERT INTO bkt_params (bkt_id, concept_id, model_version, p_initial, p_transit, p_slip, p_guess, extra_params) VALUES ('00000000-0000-0000-0000-000000000404', '00000000-0000-0000-0000-000000000204', 'Version 1', 0.20, 0.10, 0.10, 0.20, NULL);
INSERT INTO bkt_params (bkt_id, concept_id, model_version, p_initial, p_transit, p_slip, p_guess, extra_params) VALUES ('00000000-0000-0000-0000-000000000405', '00000000-0000-0000-0000-000000000205', 'Version 1', 0.20, 0.10, 0.10, 0.20, NULL);

/* Question Records */
INSERT INTO question (question_id, concept_id, prompt, explanation, type) VALUES ('00000000-0000-0000-0000-000000000501', '00000000-0000-0000-0000-000000000201', 'What is the final value of the counter?', 'The counter starts at 4, increases to 7 and then doubles to 14.', 'predict');
INSERT INTO question (question_id, concept_id, prompt, explanation, type) VALUES ('00000000-0000-0000-0000-000000000502', '00000000-0000-0000-0000-000000000201', 'Which line incorrectly records the value of the balance?', 'Line 3 subtracts 4 from 15, which should produce 11.', 'diagnose');
INSERT INTO question (question_id, concept_id, prompt, explanation, type) VALUES ('00000000-0000-0000-0000-000000000503', '00000000-0000-0000-0000-000000000201', 'What number belongs in the gap to produce the final value?', 'The difference between 17 and 9 is 8.', 'fill-in-gaps');
INSERT INTO question (question_id, concept_id, prompt, explanation, type) VALUES ('00000000-0000-0000-0000-000000000504', '00000000-0000-0000-0000-000000000202', 'Does the learner qualify for the next level?', 'A minimum requirement of 50 includes a score of exactly 50.', 'predict');
INSERT INTO question (question_id, concept_id, prompt, explanation, type) VALUES ('00000000-0000-0000-0000-000000000505', '00000000-0000-0000-0000-000000000202', 'Which line incorrectly evaluates the condition?', 'Line 3 is incorrect because 8 is equal to 8, rather than strictly greater.', 'diagnose');
INSERT INTO question (question_id, concept_id, prompt, explanation, type) VALUES ('00000000-0000-0000-0000-000000000506', '00000000-0000-0000-0000-000000000202', 'Enter the smallest whole number that satisfies the condition.', 'The smallest whole number strictly greater than 12 is 13.', 'fill-in-gaps');
INSERT INTO question (question_id, concept_id, prompt, explanation, type) VALUES ('00000000-0000-0000-0000-000000000507', '00000000-0000-0000-0000-000000000203', 'What is the final running total?', 'Starting from zero, the successive totals are 3, 8 and 10.', 'predict');
INSERT INTO question (question_id, concept_id, prompt, explanation, type) VALUES ('00000000-0000-0000-0000-000000000508', '00000000-0000-0000-0000-000000000203', 'Which line first records an incorrect running total?', 'Line 3 should produce 9 because the previous total of 4 must be retained.', 'diagnose');
INSERT INTO question (question_id, concept_id, prompt, explanation, type) VALUES ('00000000-0000-0000-0000-000000000509', '00000000-0000-0000-0000-000000000203', 'What starting total produces the final result?', 'The added values total 12. The initial value must therefore be 3.', 'fill-in-gaps');
INSERT INTO question (question_id, concept_id, prompt, explanation, type) VALUES ('00000000-0000-0000-0000-000000000510', '00000000-0000-0000-0000-000000000204', 'What is the final number of reward points?', 'The purchase exceeds 20, so the five-point reward is applied.', 'predict');
INSERT INTO question (question_id, concept_id, prompt, explanation, type) VALUES ('00000000-0000-0000-0000-000000000511', '00000000-0000-0000-0000-000000000204', 'Which line records an update that should not occur?', 'Line 4 incorrectly applies the discount because the purchase is below 50.', 'diagnose');
INSERT INTO question (question_id, concept_id, prompt, explanation, type) VALUES ('00000000-0000-0000-0000-000000000512', '00000000-0000-0000-0000-000000000204', 'What is the smallest whole-number purchase that activates the reward?', 'A purchase of exactly 30 satisfies the minimum requirement.', 'fill-in-gaps');
INSERT INTO question (question_id, concept_id, prompt, explanation, type) VALUES ('00000000-0000-0000-0000-000000000513', '00000000-0000-0000-0000-000000000205', 'What is the final total of qualifying transactions?', 'Only 7 and 9 exceed 5. Together they produce 16.', 'predict');
INSERT INTO question (question_id, concept_id, prompt, explanation, type) VALUES ('00000000-0000-0000-0000-000000000514', '00000000-0000-0000-0000-000000000205', 'Which line first adds a value that should have been excluded?', 'Line 4 adds 3 even though the minimum qualifying value is 5.', 'diagnose');
INSERT INTO question (question_id, concept_id, prompt, explanation, type) VALUES ('00000000-0000-0000-0000-000000000515', '00000000-0000-0000-0000-000000000205', 'What missing value produces the final total?', 'The qualifying known values contribute 14, so the missing value must contribute 6.', 'fill-in-gaps');

/* Question Answer Records */
INSERT INTO question_answers (question_answer_id, question_id, answer) VALUES ('00000000-0000-0000-0000-000000000601', '00000000-0000-0000-0000-000000000501', '14');
INSERT INTO question_answers (question_answer_id, question_id, answer) VALUES ('00000000-0000-0000-0000-000000000602', '00000000-0000-0000-0000-000000000502', '3');
INSERT INTO question_answers (question_answer_id, question_id, answer) VALUES ('00000000-0000-0000-0000-000000000603', '00000000-0000-0000-0000-000000000503', '8');
INSERT INTO question_answers (question_answer_id, question_id, answer) VALUES ('00000000-0000-0000-0000-000000000604', '00000000-0000-0000-0000-000000000504', 'True');
INSERT INTO question_answers (question_answer_id, question_id, answer) VALUES ('00000000-0000-0000-0000-000000000605', '00000000-0000-0000-0000-000000000505', '3');
INSERT INTO question_answers (question_answer_id, question_id, answer) VALUES ('00000000-0000-0000-0000-000000000606', '00000000-0000-0000-0000-000000000506', '13');
INSERT INTO question_answers (question_answer_id, question_id, answer) VALUES ('00000000-0000-0000-0000-000000000607', '00000000-0000-0000-0000-000000000507', '10');
INSERT INTO question_answers (question_answer_id, question_id, answer) VALUES ('00000000-0000-0000-0000-000000000608', '00000000-0000-0000-0000-000000000508', '3');
INSERT INTO question_answers (question_answer_id, question_id, answer) VALUES ('00000000-0000-0000-0000-000000000609', '00000000-0000-0000-0000-000000000509', '3');
INSERT INTO question_answers (question_answer_id, question_id, answer) VALUES ('00000000-0000-0000-0000-000000000610', '00000000-0000-0000-0000-000000000510', '15');
INSERT INTO question_answers (question_answer_id, question_id, answer) VALUES ('00000000-0000-0000-0000-000000000611', '00000000-0000-0000-0000-000000000511', '4');
INSERT INTO question_answers (question_answer_id, question_id, answer) VALUES ('00000000-0000-0000-0000-000000000612', '00000000-0000-0000-0000-000000000512', '30');
INSERT INTO question_answers (question_answer_id, question_id, answer) VALUES ('00000000-0000-0000-0000-000000000613', '00000000-0000-0000-0000-000000000513', '16');
INSERT INTO question_answers (question_answer_id, question_id, answer) VALUES ('00000000-0000-0000-0000-000000000614', '00000000-0000-0000-0000-000000000514', '4');
INSERT INTO question_answers (question_answer_id, question_id, answer) VALUES ('00000000-0000-0000-0000-000000000615', '00000000-0000-0000-0000-000000000515', '6');
INSERT INTO question_answers (question_answer_id, question_id, answer) VALUES ('00000000-0000-0000-0000-000000000616', '00000000-0000-0000-0000-000000000504', 'Yes');

/* Question Line Records */
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000501', 1, 'Counter starts at 4', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000501', 2, 'Increase counter by 3', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000501', 3, 'Double the counter', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000502', 1, 'Starting balance — 10', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000502', 2, 'Deposit 5 — balance 15', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000502', 3, 'Withdraw 4 — balance 9', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000503', 1, 'Starting value — 9', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000503', 2, 'Increase by ___', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000503', 3, 'Final value — 17', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000504', 1, 'Score — 50', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000504', 2, 'Minimum qualifying score — 50', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000505', 1, '8 is greater than 5 — True', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000505', 2, '8 is less than 10 — True', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000505', 3, '8 is greater than 8 — True', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000506', 1, 'Missing value — ___', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000506', 2, 'Required condition — strictly greater than 12', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000507', 1, 'Starting total — 0', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000507', 2, 'Values to accumulate — 3, 5, 2', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000508', 1, 'Starting total — 0', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000508', 2, 'Add 4 — total 4', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000508', 3, 'Add 5 — total 5', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000508', 4, 'Add 2 — total 7', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000509', 1, 'Starting total — ___', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000509', 2, 'Values to accumulate — 4, 6, 2', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000509', 3, 'Final total — 15', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000510', 1, 'Starting reward points — 10', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000510', 2, 'Purchase amount — 25', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000510', 3, 'Reward for purchases above 20', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000510', 4, 'Add 5 points', 1);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000511', 1, 'Purchase amount — 40', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000511', 2, 'Minimum purchase for discount — 50', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000511', 3, 'Original price — 40', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000511', 4, 'Discount applied — final price 35', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000512', 1, 'Purchase amount — ___', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000512', 2, 'Minimum purchase for reward — 30', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000512', 3, 'Reward activated', 1);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000513', 1, 'Starting total — 0', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000513', 2, 'Transactions — 2, 7, 5, 9', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000513', 3, 'Include transactions above 5', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000513', 4, 'Add qualifying amounts to the total', 1);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000514', 1, 'Minimum qualifying value — 5', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000514', 2, 'Starting total — 0', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000514', 3, 'Process 7 — total 7', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000514', 4, 'Process 3 — total 10', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000514', 5, 'Process 6 — total 16', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000515', 1, 'Starting total — 0', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000515', 2, 'Values — 8, 2, ___, 6', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000515', 3, 'Include values greater than 5', 0);
INSERT INTO question_lines (question_id, line_idx, content, indentation_level) VALUES ('00000000-0000-0000-0000-000000000515', 4, 'Final total — 20', 0);

/* Question Option Records */
INSERT INTO question_options (question_id, content, order_idx) VALUES ('00000000-0000-0000-0000-000000000501', '7', 0);
INSERT INTO question_options (question_id, content, order_idx) VALUES ('00000000-0000-0000-0000-000000000501', '11', 1);
INSERT INTO question_options (question_id, content, order_idx) VALUES ('00000000-0000-0000-0000-000000000501', '14', 2);
INSERT INTO question_options (question_id, content, order_idx) VALUES ('00000000-0000-0000-0000-000000000501', '8', 3);
INSERT INTO question_options (question_id, content, order_idx) VALUES ('00000000-0000-0000-0000-000000000504', 'True', 0);
INSERT INTO question_options (question_id, content, order_idx) VALUES ('00000000-0000-0000-0000-000000000504', 'False', 1);
INSERT INTO question_options (question_id, content, order_idx) VALUES ('00000000-0000-0000-0000-000000000507', '5', 0);
INSERT INTO question_options (question_id, content, order_idx) VALUES ('00000000-0000-0000-0000-000000000507', '8', 1);
INSERT INTO question_options (question_id, content, order_idx) VALUES ('00000000-0000-0000-0000-000000000507', '12', 2);
INSERT INTO question_options (question_id, content, order_idx) VALUES ('00000000-0000-0000-0000-000000000507', '10', 3);
INSERT INTO question_options (question_id, content, order_idx) VALUES ('00000000-0000-0000-0000-000000000510', '10', 0);
INSERT INTO question_options (question_id, content, order_idx) VALUES ('00000000-0000-0000-0000-000000000510', '15', 1);
INSERT INTO question_options (question_id, content, order_idx) VALUES ('00000000-0000-0000-0000-000000000510', '25', 2);
INSERT INTO question_options (question_id, content, order_idx) VALUES ('00000000-0000-0000-0000-000000000510', '5', 3);
INSERT INTO question_options (question_id, content, order_idx) VALUES ('00000000-0000-0000-0000-000000000513', '23', 0);
INSERT INTO question_options (question_id, content, order_idx) VALUES ('00000000-0000-0000-0000-000000000513', '21', 1);
INSERT INTO question_options (question_id, content, order_idx) VALUES ('00000000-0000-0000-0000-000000000513', '16', 2);
INSERT INTO question_options (question_id, content, order_idx) VALUES ('00000000-0000-0000-0000-000000000513', '9', 3);

/* Sub Lesson Records */
INSERT INTO sub_lessons (task_id, content, order_idx, diagram_path) VALUES ('00000000-0000-0000-0000-000000000301', 'A stored value represents the current state of something, such as a balance or counter.', 0, NULL);
INSERT INTO sub_lessons (task_id, content, order_idx, diagram_path) VALUES ('00000000-0000-0000-0000-000000000301', 'Each update uses the current value. Trace operations in the order they occur.', 1, NULL);
INSERT INTO sub_lessons (task_id, content, order_idx, diagram_path) VALUES ('00000000-0000-0000-0000-000000000304', 'A comparison produces one of two outcomes, true or false.', 0, NULL);
INSERT INTO sub_lessons (task_id, content, order_idx, diagram_path) VALUES ('00000000-0000-0000-0000-000000000304', 'Pay attention to boundaries. A minimum requirement includes equality, while a strict comparison excludes it.', 1, NULL);
INSERT INTO sub_lessons (task_id, content, order_idx, diagram_path) VALUES ('00000000-0000-0000-0000-000000000307', 'An accumulator stores a result that develops as successive values are processed.', 0, NULL);
INSERT INTO sub_lessons (task_id, content, order_idx, diagram_path) VALUES ('00000000-0000-0000-0000-000000000307', 'Begin with the initial total and retain the result of each addition before processing the next value.', 1, NULL);
INSERT INTO sub_lessons (task_id, content, order_idx, diagram_path) VALUES ('00000000-0000-0000-0000-000000000310', 'Conditional updates occur only when their associated condition is satisfied.', 0, NULL);
INSERT INTO sub_lessons (task_id, content, order_idx, diagram_path) VALUES ('00000000-0000-0000-0000-000000000310', 'When the condition is false, the stored value remains unchanged.', 1, NULL);
INSERT INTO sub_lessons (task_id, content, order_idx, diagram_path) VALUES ('00000000-0000-0000-0000-000000000313', 'Selective accumulation combines comparisons with running totals.', 0, NULL);
INSERT INTO sub_lessons (task_id, content, order_idx, diagram_path) VALUES ('00000000-0000-0000-0000-000000000313', 'Evaluate each value against the condition and add only those that qualify.', 1, NULL);

/* Task Concept Records */
INSERT INTO task_concepts (task_id, concept_id) VALUES ('00000000-0000-0000-0000-000000000301', '00000000-0000-0000-0000-000000000201');
INSERT INTO task_concepts (task_id, concept_id) VALUES ('00000000-0000-0000-0000-000000000302', '00000000-0000-0000-0000-000000000201');
INSERT INTO task_concepts (task_id, concept_id) VALUES ('00000000-0000-0000-0000-000000000303', '00000000-0000-0000-0000-000000000201');
INSERT INTO task_concepts (task_id, concept_id) VALUES ('00000000-0000-0000-0000-000000000304', '00000000-0000-0000-0000-000000000202');
INSERT INTO task_concepts (task_id, concept_id) VALUES ('00000000-0000-0000-0000-000000000305', '00000000-0000-0000-0000-000000000202');
INSERT INTO task_concepts (task_id, concept_id) VALUES ('00000000-0000-0000-0000-000000000306', '00000000-0000-0000-0000-000000000202');
INSERT INTO task_concepts (task_id, concept_id) VALUES ('00000000-0000-0000-0000-000000000307', '00000000-0000-0000-0000-000000000203');
INSERT INTO task_concepts (task_id, concept_id) VALUES ('00000000-0000-0000-0000-000000000308', '00000000-0000-0000-0000-000000000203');
INSERT INTO task_concepts (task_id, concept_id) VALUES ('00000000-0000-0000-0000-000000000309', '00000000-0000-0000-0000-000000000203');
INSERT INTO task_concepts (task_id, concept_id) VALUES ('00000000-0000-0000-0000-000000000310', '00000000-0000-0000-0000-000000000204');
INSERT INTO task_concepts (task_id, concept_id) VALUES ('00000000-0000-0000-0000-000000000311', '00000000-0000-0000-0000-000000000204');
INSERT INTO task_concepts (task_id, concept_id) VALUES ('00000000-0000-0000-0000-000000000312', '00000000-0000-0000-0000-000000000204');
INSERT INTO task_concepts (task_id, concept_id) VALUES ('00000000-0000-0000-0000-000000000313', '00000000-0000-0000-0000-000000000205');
INSERT INTO task_concepts (task_id, concept_id) VALUES ('00000000-0000-0000-0000-000000000314', '00000000-0000-0000-0000-000000000205');
INSERT INTO task_concepts (task_id, concept_id) VALUES ('00000000-0000-0000-0000-000000000315', '00000000-0000-0000-0000-000000000205');

/* Task Question Records */
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000301', '00000000-0000-0000-0000-000000000501', 0);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000301', '00000000-0000-0000-0000-000000000502', 1);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000302', '00000000-0000-0000-0000-000000000501', 0);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000302', '00000000-0000-0000-0000-000000000502', 1);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000302', '00000000-0000-0000-0000-000000000503', 2);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000303', '00000000-0000-0000-0000-000000000503', 0);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000304', '00000000-0000-0000-0000-000000000504', 0);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000304', '00000000-0000-0000-0000-000000000505', 1);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000305', '00000000-0000-0000-0000-000000000504', 0);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000305', '00000000-0000-0000-0000-000000000505', 1);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000305', '00000000-0000-0000-0000-000000000506', 2);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000306', '00000000-0000-0000-0000-000000000506', 0);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000307', '00000000-0000-0000-0000-000000000507', 0);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000307', '00000000-0000-0000-0000-000000000508', 1);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000308', '00000000-0000-0000-0000-000000000507', 0);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000308', '00000000-0000-0000-0000-000000000508', 1);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000308', '00000000-0000-0000-0000-000000000509', 2);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000309', '00000000-0000-0000-0000-000000000509', 0);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000310', '00000000-0000-0000-0000-000000000510', 0);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000310', '00000000-0000-0000-0000-000000000511', 1);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000311', '00000000-0000-0000-0000-000000000510', 0);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000311', '00000000-0000-0000-0000-000000000511', 1);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000311', '00000000-0000-0000-0000-000000000512', 2);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000312', '00000000-0000-0000-0000-000000000512', 0);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000313', '00000000-0000-0000-0000-000000000513', 0);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000313', '00000000-0000-0000-0000-000000000514', 1);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000314', '00000000-0000-0000-0000-000000000513', 0);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000314', '00000000-0000-0000-0000-000000000514', 1);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000314', '00000000-0000-0000-0000-000000000515', 2);
INSERT INTO task_questions (task_id, question_id, order_idx) VALUES ('00000000-0000-0000-0000-000000000315', '00000000-0000-0000-0000-000000000515', 0);

/* Task Attempt Records */
INSERT INTO task_attempts (t_attempt_id, learner_id, task_id, started_at, completed_at, score) VALUES ('00000000-0000-0000-0000-000000000701', '00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000301', '2026-12-02T10:00:00+00:00', '2026-12-02T10:02:00+00:00', 2);
INSERT INTO task_attempts (t_attempt_id, learner_id, task_id, started_at, completed_at, score) VALUES ('00000000-0000-0000-0000-000000000702', '00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000304', '2026-12-02T10:05:00+00:00', '2026-12-02T10:07:00+00:00', 2);
INSERT INTO task_attempts (t_attempt_id, learner_id, task_id, started_at, completed_at, score) VALUES ('00000000-0000-0000-0000-000000000703', '00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000310', '2026-12-02T10:10:00+00:00', '2026-12-02T10:12:00+00:00', 2);
INSERT INTO task_attempts (t_attempt_id, learner_id, task_id, started_at, completed_at, score) VALUES ('00000000-0000-0000-0000-000000000704', '00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000307', '2026-12-03T10:00:00+00:00', '2026-12-03T10:02:00+00:00', 0);
INSERT INTO task_attempts (t_attempt_id, learner_id, task_id, started_at, completed_at, score) VALUES ('00000000-0000-0000-0000-000000000705', '00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000308', '2026-12-04T10:00:00+00:00', '2026-12-04T10:03:00+00:00', 0);
INSERT INTO task_attempts (t_attempt_id, learner_id, task_id, started_at, completed_at, score) VALUES ('00000000-0000-0000-0000-000000000706', '00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000308', '2026-12-05T10:00:00+00:00', '2026-12-05T10:03:00+00:00', 0);

/* Question Attempt Records */
INSERT INTO question_attempts (q_attempt_id, t_attempt_id, question_id, started_at, completed_at, is_correct, flagged) VALUES ('00000000-0000-0000-0000-000000000801', '00000000-0000-0000-0000-000000000701', '00000000-0000-0000-0000-000000000501', '2026-12-02T10:00:00+00:00', '2026-12-02T10:01:00+00:00', 1, 0);
INSERT INTO question_attempts (q_attempt_id, t_attempt_id, question_id, started_at, completed_at, is_correct, flagged) VALUES ('00000000-0000-0000-0000-000000000802', '00000000-0000-0000-0000-000000000701', '00000000-0000-0000-0000-000000000502', '2026-12-02T10:01:00+00:00', '2026-12-02T10:02:00+00:00', 1, 0);
INSERT INTO question_attempts (q_attempt_id, t_attempt_id, question_id, started_at, completed_at, is_correct, flagged) VALUES ('00000000-0000-0000-0000-000000000803', '00000000-0000-0000-0000-000000000702', '00000000-0000-0000-0000-000000000504', '2026-12-02T10:05:00+00:00', '2026-12-02T10:06:00+00:00', 1, 0);
INSERT INTO question_attempts (q_attempt_id, t_attempt_id, question_id, started_at, completed_at, is_correct, flagged) VALUES ('00000000-0000-0000-0000-000000000804', '00000000-0000-0000-0000-000000000702', '00000000-0000-0000-0000-000000000505', '2026-12-02T10:06:00+00:00', '2026-12-02T10:07:00+00:00', 1, 0);
INSERT INTO question_attempts (q_attempt_id, t_attempt_id, question_id, started_at, completed_at, is_correct, flagged) VALUES ('00000000-0000-0000-0000-000000000805', '00000000-0000-0000-0000-000000000703', '00000000-0000-0000-0000-000000000510', '2026-12-02T10:10:00+00:00', '2026-12-02T10:11:00+00:00', 1, 0);
INSERT INTO question_attempts (q_attempt_id, t_attempt_id, question_id, started_at, completed_at, is_correct, flagged) VALUES ('00000000-0000-0000-0000-000000000806', '00000000-0000-0000-0000-000000000703', '00000000-0000-0000-0000-000000000511', '2026-12-02T10:11:00+00:00', '2026-12-02T10:12:00+00:00', 1, 0);
INSERT INTO question_attempts (q_attempt_id, t_attempt_id, question_id, started_at, completed_at, is_correct, flagged) VALUES ('00000000-0000-0000-0000-000000000807', '00000000-0000-0000-0000-000000000704', '00000000-0000-0000-0000-000000000507', '2026-12-03T10:00:00+00:00', '2026-12-03T10:01:00+00:00', 0, 0);
INSERT INTO question_attempts (q_attempt_id, t_attempt_id, question_id, started_at, completed_at, is_correct, flagged) VALUES ('00000000-0000-0000-0000-000000000808', '00000000-0000-0000-0000-000000000704', '00000000-0000-0000-0000-000000000508', '2026-12-03T10:01:00+00:00', '2026-12-03T10:02:00+00:00', 0, 1);
INSERT INTO question_attempts (q_attempt_id, t_attempt_id, question_id, started_at, completed_at, is_correct, flagged) VALUES ('00000000-0000-0000-0000-000000000809', '00000000-0000-0000-0000-000000000705', '00000000-0000-0000-0000-000000000507', '2026-12-04T10:00:00+00:00', '2026-12-04T10:01:00+00:00', 0, 0);
INSERT INTO question_attempts (q_attempt_id, t_attempt_id, question_id, started_at, completed_at, is_correct, flagged) VALUES ('00000000-0000-0000-0000-000000000810', '00000000-0000-0000-0000-000000000705', '00000000-0000-0000-0000-000000000508', '2026-12-04T10:01:00+00:00', '2026-12-04T10:02:00+00:00', 0, 0);
INSERT INTO question_attempts (q_attempt_id, t_attempt_id, question_id, started_at, completed_at, is_correct, flagged) VALUES ('00000000-0000-0000-0000-000000000811', '00000000-0000-0000-0000-000000000705', '00000000-0000-0000-0000-000000000509', '2026-12-04T10:02:00+00:00', '2026-12-04T10:03:00+00:00', 0, 0);
INSERT INTO question_attempts (q_attempt_id, t_attempt_id, question_id, started_at, completed_at, is_correct, flagged) VALUES ('00000000-0000-0000-0000-000000000812', '00000000-0000-0000-0000-000000000706', '00000000-0000-0000-0000-000000000507', '2026-12-05T10:00:00+00:00', '2026-12-05T10:01:00+00:00', 0, 0);
INSERT INTO question_attempts (q_attempt_id, t_attempt_id, question_id, started_at, completed_at, is_correct, flagged) VALUES ('00000000-0000-0000-0000-000000000813', '00000000-0000-0000-0000-000000000706', '00000000-0000-0000-0000-000000000508', '2026-12-05T10:01:00+00:00', '2026-12-05T10:02:00+00:00', 0, 0);
INSERT INTO question_attempts (q_attempt_id, t_attempt_id, question_id, started_at, completed_at, is_correct, flagged) VALUES ('00000000-0000-0000-0000-000000000814', '00000000-0000-0000-0000-000000000706', '00000000-0000-0000-0000-000000000509', '2026-12-05T10:02:00+00:00', '2026-12-05T10:03:00+00:00', 0, 0);

/* Mastery Records */
INSERT INTO mastery (mastery_id, learner_id, concept_id, q_attempt_id, probability, recorded_at) VALUES ('00000000-0000-0000-0000-000000000901', '00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000201', '00000000-0000-0000-0000-000000000801', 0.576471, '2026-12-02T10:01:00+00:00');
INSERT INTO mastery (mastery_id, learner_id, concept_id, q_attempt_id, probability, recorded_at) VALUES ('00000000-0000-0000-0000-000000000902', '00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000201', '00000000-0000-0000-0000-000000000802', 0.873684, '2026-12-02T10:02:00+00:00');
INSERT INTO mastery (mastery_id, learner_id, concept_id, q_attempt_id, probability, recorded_at) VALUES ('00000000-0000-0000-0000-000000000903', '00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000202', '00000000-0000-0000-0000-000000000803', 0.576471, '2026-12-02T10:06:00+00:00');
INSERT INTO mastery (mastery_id, learner_id, concept_id, q_attempt_id, probability, recorded_at) VALUES ('00000000-0000-0000-0000-000000000904', '00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000202', '00000000-0000-0000-0000-000000000804', 0.873684, '2026-12-02T10:07:00+00:00');
INSERT INTO mastery (mastery_id, learner_id, concept_id, q_attempt_id, probability, recorded_at) VALUES ('00000000-0000-0000-0000-000000000905', '00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000204', '00000000-0000-0000-0000-000000000805', 0.576471, '2026-12-02T10:11:00+00:00');
INSERT INTO mastery (mastery_id, learner_id, concept_id, q_attempt_id, probability, recorded_at) VALUES ('00000000-0000-0000-0000-000000000906', '00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000201', '00000000-0000-0000-0000-000000000805', 0.911728, '2026-12-02T10:11:00+00:00');
INSERT INTO mastery (mastery_id, learner_id, concept_id, q_attempt_id, probability, recorded_at) VALUES ('00000000-0000-0000-0000-000000000907', '00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000202', '00000000-0000-0000-0000-000000000805', 0.902217, '2026-12-02T10:11:00+00:00');
INSERT INTO mastery (mastery_id, learner_id, concept_id, q_attempt_id, probability, recorded_at) VALUES ('00000000-0000-0000-0000-000000000908', '00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000204', '00000000-0000-0000-0000-000000000806', 0.873684, '2026-12-02T10:12:00+00:00');
INSERT INTO mastery (mastery_id, learner_id, concept_id, q_attempt_id, probability, recorded_at) VALUES ('00000000-0000-0000-0000-000000000909', '00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000201', '00000000-0000-0000-0000-000000000806', 0.932716, '2026-12-02T10:12:00+00:00');
INSERT INTO mastery (mastery_id, learner_id, concept_id, q_attempt_id, probability, recorded_at) VALUES ('00000000-0000-0000-0000-000000000910', '00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000202', '00000000-0000-0000-0000-000000000806', 0.919654, '2026-12-02T10:12:00+00:00');
INSERT INTO mastery (mastery_id, learner_id, concept_id, q_attempt_id, probability, recorded_at) VALUES ('00000000-0000-0000-0000-000000000911', '00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000203', '00000000-0000-0000-0000-000000000807', 0.127273, '2026-12-03T10:01:00+00:00');
INSERT INTO mastery (mastery_id, learner_id, concept_id, q_attempt_id, probability, recorded_at) VALUES ('00000000-0000-0000-0000-000000000912', '00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000203', '00000000-0000-0000-0000-000000000808', 0.116113, '2026-12-03T10:02:00+00:00');
INSERT INTO mastery (mastery_id, learner_id, concept_id, q_attempt_id, probability, recorded_at) VALUES ('00000000-0000-0000-0000-000000000913', '00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000203', '00000000-0000-0000-0000-000000000809', 0.114540, '2026-12-04T10:01:00+00:00');
INSERT INTO mastery (mastery_id, learner_id, concept_id, q_attempt_id, probability, recorded_at) VALUES ('00000000-0000-0000-0000-000000000914', '00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000203', '00000000-0000-0000-0000-000000000810', 0.114321, '2026-12-04T10:02:00+00:00');
INSERT INTO mastery (mastery_id, learner_id, concept_id, q_attempt_id, probability, recorded_at) VALUES ('00000000-0000-0000-0000-000000000915', '00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000203', '00000000-0000-0000-0000-000000000811', 0.114291, '2026-12-04T10:03:00+00:00');
INSERT INTO mastery (mastery_id, learner_id, concept_id, q_attempt_id, probability, recorded_at) VALUES ('00000000-0000-0000-0000-000000000916', '00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000203', '00000000-0000-0000-0000-000000000812', 0.114286, '2026-12-05T10:01:00+00:00');
INSERT INTO mastery (mastery_id, learner_id, concept_id, q_attempt_id, probability, recorded_at) VALUES ('00000000-0000-0000-0000-000000000917', '00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000203', '00000000-0000-0000-0000-000000000813', 0.1142858, '2026-12-05T10:02:00+00:00');
INSERT INTO mastery (mastery_id, learner_id, concept_id, q_attempt_id, probability, recorded_at) VALUES ('00000000-0000-0000-0000-000000000918', '00000000-0000-0000-0000-000000000002', '00000000-0000-0000-0000-000000000203', '00000000-0000-0000-0000-000000000814', 0.1142857, '2026-12-05T10:03:00+00:00');

COMMIT;
