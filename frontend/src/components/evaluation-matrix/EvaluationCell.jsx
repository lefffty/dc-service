import {FormControl, MenuItem, Select} from "@mui/material";

const getCellColor = (value, min, max) => {
    if (value === null || value === undefined || max === min) {
        return "#f1f3f9";
    }
    const ratio = Math.max(0, Math.min(1, (value - min) / (max - min)));
    const hue = 4 + ratio * 126;
    return `hsl(${hue} 72% 91%)`;
};

const EvaluationCell = ({alternative, criterion, evaluations, value, onChange}) => {
    const selected = evaluations.find((evaluation) => evaluation.id === value);
    const minValue = evaluations[0]?.median_value ?? 0;
    const maxValue = evaluations[evaluations.length - 1]?.median_value ?? 0;

    return (
        <FormControl size="small" fullWidth>
            <Select
                value={value ?? ""}
                displayEmpty
                onChange={(event) => onChange(
                    alternative.id,
                    criterion.criterion_id,
                    Number(event.target.value) || null,
                )}
                inputProps={{
                    "aria-label": `${alternative.name}, ${criterion.name}`,
                }}
                renderValue={(evaluationId) => (
                    evaluations.find((evaluation) => evaluation.id === evaluationId)?.name
                    || "Выберите"
                )}
                sx={{
                    minWidth: 130,
                    backgroundColor: getCellColor(selected?.median_value, minValue, maxValue),
                    fontWeight: selected ? 700 : 400,
                    "& .MuiSelect-select": {py: 1},
                }}
            >
                <MenuItem value="">
                    <em>Не выбрано</em>
                </MenuItem>
                {evaluations.map((evaluation) => (
                    <MenuItem key={evaluation.id} value={evaluation.id}>
                        {evaluation.name}
                    </MenuItem>
                ))}
            </Select>
        </FormControl>
    );
};

export default EvaluationCell;
