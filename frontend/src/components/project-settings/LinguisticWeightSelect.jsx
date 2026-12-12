import {
    FormControl,
    InputLabel,
    MenuItem,
    Select,
    Stack,
    Tooltip,
    Typography,
} from "@mui/material";

const formatNumber = (value) => Number(value).toLocaleString("ru-RU", {
    maximumFractionDigits: 3,
});

const LinguisticWeightSelect = ({criterion, evaluations, value, onChange}) => {
    const labelId = `weight-label-${criterion.criterion_id}`;
    const selected = evaluations.find((evaluation) => evaluation.id === value);

    return (
        <FormControl size="small" fullWidth>
            <InputLabel id={labelId}>Нечёткий вес</InputLabel>
            <Select
                labelId={labelId}
                label="Нечёткий вес"
                value={value ?? ""}
                onChange={(event) => onChange(criterion.criterion_id, Number(event.target.value))}
                inputProps={{"aria-label": `Вес для ${criterion.name}`}}
                renderValue={(evaluationId) => (
                    evaluations.find((evaluation) => evaluation.id === evaluationId)?.name
                    || "Выберите вес"
                )}
            >
                {evaluations.map((evaluation) => (
                    <MenuItem key={evaluation.id} value={evaluation.id}>
                        <Tooltip
                            title={`Нечёткое число: (${formatNumber(evaluation.lower_value)}, ${formatNumber(evaluation.median_value)}, ${formatNumber(evaluation.upper_value)})`}
                            placement="right"
                        >
                            <Stack sx={{width: "100%"}}>
                                <Typography variant="body2">{evaluation.name}</Typography>
                                <Typography variant="caption" color="text.secondary">
                                    ({formatNumber(evaluation.lower_value)}, {formatNumber(evaluation.median_value)}, {formatNumber(evaluation.upper_value)})
                                </Typography>
                            </Stack>
                        </Tooltip>
                    </MenuItem>
                ))}
            </Select>
            {selected && (
                <Typography variant="caption" color="text.secondary" sx={{mt: .5}}>
                    Нечёткое число: {formatNumber(selected.lower_value)}, {formatNumber(selected.median_value)}, {formatNumber(selected.upper_value)}
                </Typography>
            )}
        </FormControl>
    );
};

export default LinguisticWeightSelect;
