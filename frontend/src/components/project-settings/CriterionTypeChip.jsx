import {Chip} from "@mui/material";

const typeLabels = {
    benefit: "Benefit",
    cost: "Cost",
};

const CriterionTypeChip = ({type}) => (
    <Chip
        size="small"
        color={type === "benefit" ? "success" : "error"}
        label={typeLabels[type] || type}
        sx={{fontWeight: 700, minWidth: 84}}
    />
);

export default CriterionTypeChip;
