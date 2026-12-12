import {
    Paper,
    Table,
    TableBody,
    TableCell,
    TableContainer,
    TableHead,
    TableRow,
    Typography,
} from "@mui/material";
import EvaluationCell from "./EvaluationCell.jsx";

const FuzzyEvaluationMatrix = ({
    alternatives,
    criteria,
    evaluations,
    values,
    onChange,
}) => (
    <TableContainer
        component={Paper}
        sx={{
            maxHeight: "min(68vh, 720px)",
            borderRadius: 3,
            border: "1px solid #e6e9f4",
            boxShadow: "0 8px 26px rgba(44,58,112,.06)",
        }}
    >
        <Table stickyHeader aria-label="Матрица экспертных оценок" sx={{minWidth: 780}}>
            <TableHead>
                <TableRow>
                    <TableCell
                        sx={{
                            minWidth: 220,
                            position: "sticky",
                            left: 0,
                            zIndex: 4,
                            backgroundColor: "#f5f6ff",
                            fontWeight: 800,
                        }}
                    >
                        Альтернатива / критерий
                    </TableCell>
                    {criteria.map((criterion) => (
                        <TableCell
                            key={criterion.criterion_id}
                            align="center"
                            sx={{minWidth: 190, backgroundColor: "#f5f6ff"}}
                        >
                            <Typography variant="body2" fontWeight={800}>
                                {criterion.name}
                            </Typography>
                            <Typography variant="caption" color="text.secondary">
                                {criterion.criterion_type === "benefit" ? "Benefit" : "Cost"}
                                {criterion.weight_name ? ` · вес: ${criterion.weight_name}` : ""}
                            </Typography>
                        </TableCell>
                    ))}
                </TableRow>
            </TableHead>
            <TableBody>
                {alternatives.map((alternative) => (
                    <TableRow key={alternative.id} hover>
                        <TableCell
                            sx={{
                                position: "sticky",
                                left: 0,
                                zIndex: 2,
                                backgroundColor: "#fff",
                                fontWeight: 750,
                            }}
                        >
                            {alternative.name}
                            <Typography variant="caption" display="block" color="text.secondary">
                                {[alternative.city, alternative.region].filter(Boolean).join(", ")}
                            </Typography>
                        </TableCell>
                        {criteria.map((criterion) => (
                            <TableCell key={criterion.criterion_id}>
                                <EvaluationCell
                                    alternative={alternative}
                                    criterion={criterion}
                                    evaluations={evaluations}
                                    value={values[`${alternative.id}:${criterion.criterion_id}`]}
                                    onChange={onChange}
                                />
                            </TableCell>
                        ))}
                    </TableRow>
                ))}
            </TableBody>
        </Table>
    </TableContainer>
);

export default FuzzyEvaluationMatrix;
