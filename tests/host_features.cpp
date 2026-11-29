#include <cstdio>
#include "doorbell_board_starter/features.h"
int main(){FeaturePipeline p;FeatCfg c;if(!p.begin(c))return 2;float x[480],o[40];while(fread(x,4,480,stdin)==480){p.compute(x,o);fwrite(o,4,40,stdout);}return 0;}