import {
    FormControl,
    InputLabel,
    MenuItem,
    Paper,
    Select,
    Table,
    TableBody,
    TableCell,
    TableContainer,
    TableHead,
    TableRow,
    Tooltip,
    Typography,
} from "@mui/material";
import InfoOutlinedIcon from "@mui/icons-material/InfoOutlined";
import CriterionTypeChip from "./CriterionTypeChip.jsx";
import LinguisticWeightSelect from "./LinguisticWeightSelect.jsx";

const CriterionTypeSelect = ({criterion, onChange}) => {
    const labelId = `type-label-${criterion.criterion_id}`;

    return (
        <FormControl size="small" fullWidth>
            <InputLabel id={labelId}>Тип</InputLabel>
            <Select
                labelId={labelId}
                label="Тип"
                value={criterion.criterion_type}
                onChange={(event) => onChange(criterion.criterion_id, event.target.value)}
                inputProps={{"aria-label": `Тип критерия ${criterion.name}`}}
                renderValue={(type) => <CriterionTypeChip type={type}/>}
            >
                <MenuItem value="cost"><CriterionTypeChip type="cost"/></MenuItem>
                <MenuItem value="benefit"><CriterionTypeChip type="benefit"/></MenuItem>
            </Select>
        </FormControl>
    );
};

const CriteriaTable = ({criteria, evaluations, onTypeChange, onWeightChange}) => (
    <TableContainer
        component={Paper}
        sx={{borderRadius: 3, border: "1px solid #e6e9f4", boxShadow: "0 8px 26px rgba(44, 58, 112, .06)"}}
    >
        <Table aria-label="Настройки критериев проекта" sx={{minWidth: 780}}>
            <TableHead>
                <TableRow sx={{backgroundColor: "#f5f6ff"}}>
                    <TableCell sx={{fontWeight: 800, width: "7%"}}>№</TableCell>
                    <TableCell sx={{fontWeight: 800, width: "43%"}}>Критерий</TableCell>
                    <TableCell sx={{fontWeight: 800, width: "20%"}}>Тип критерия</TableCell>
                    <TableCell sx={{fontWeight: 800, width: "30%"}}>Вес</TableCell>
                </TableRow>
            </TableHead>
            <TableBody>
                {criteria.map((criterion, index) => (
                    <TableRow key={criterion.criterion_id} hover>
                        <TableCell sx={{color: "text.secondary", fontWeight: 700}}>
                            {String(index + 1).padStart(2, "0")}
                        </TableCell>
                        <TableCell>
                            <Typography fontWeight={700}>{criterion.name}</Typography>
                            {criterion.description && (
                                <Tooltip title={criterion.description} placement="top-start">
                                    <InfoOutlinedIcon
                                        aria-label={`Описание: ${criterion.name}`}
                                        fontSize="small"
                                        sx={{color: "#777f98", mt: .5, cursor: "help"}}
                                    />
                                </Tooltip>
                            )}
                        </TableCell>
                        <TableCell>
                            <CriterionTypeSelect criterion={criterion} onChange={onTypeChange}/>
                        </TableCell>
                        <TableCell>
                            <LinguisticWeightSelect
                                criterion={criterion}
                                evaluations={evaluations}
                                value={criterion.weight_id}
                                onChange={onWeightChange}
                            />
                        </TableCell>
                    </TableRow>
                ))}
            </TableBody>
        </Table>
    </TableContainer>
);

export default CriteriaTable;
